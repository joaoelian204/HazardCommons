"""CLI de HazardCommons: adaptador de entrada que solo arranca el kernel, invoca casos de uso y muestra resultados."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Annotated

import typer

from hazardcommons_cli.figures import figures_app
from hazardcommons_cli.research import register_research_commands
from hazardcommons_cli.session import DEFAULT_CONFIG, EXPECTED_ERRORS, ConfigPath, boot, fail, pipeline_section
from hazardcommons_cli.territory import locations_app
from hazardcommons_core.application import BuildRelease, IngestSource, MatchEvents, ProcessSource
from hazardcommons_core.config import KernelConfig, load_sources
from hazardcommons_core.domain import SourceStatus
from hazardcommons_core.ports import FetchRequest, Publisher, QueryEngine, QueryError

app = typer.Typer(help="HazardCommons: datos de amenazas naturales con procedencia verificable.", no_args_is_help=True)
plugins_app = typer.Typer(help="Plugins acoplados al core.", no_args_is_help=True)
sources_app = typer.Typer(help="Registro de fuentes.", no_args_is_help=True)
catalog_app = typer.Typer(help="Catálogo de releases publicadas.", no_args_is_help=True)
app.add_typer(plugins_app, name="plugins")
app.add_typer(sources_app, name="sources")
app.add_typer(catalog_app, name="catalog")
app.add_typer(locations_app, name="locations")
app.add_typer(figures_app, name="figures")


def _parse_params(raw_params: list[str]) -> dict[str, str]:
    malformed = [param for param in raw_params if "=" not in param]
    if malformed:
        raise fail(f"Parámetros mal formados (usa clave=valor): {malformed}")
    return dict(param.split("=", 1) for param in raw_params)


@plugins_app.command("list")
def plugins_list(config: ConfigPath = DEFAULT_CONFIG) -> None:
    """Muestra los plugins acoplados y qué puerto o conector provee cada uno."""
    kernel, _ = boot(config)
    for plugin_info in kernel.plugins:
        typer.echo(f"{plugin_info.name:<22} api v{plugin_info.api_version}  {plugin_info.origin}")
    typer.echo("\nEnlaces:")
    for binding in kernel.registry.bindings():
        typer.echo(f"  {binding.key:<70} <- {binding.provider}")


@sources_app.command("validate")
def sources_validate(config: ConfigPath = DEFAULT_CONFIG) -> None:
    """Comprueba que ninguna fuente 'active' incumpla el checklist de onboarding."""
    kernel_config = KernelConfig.from_toml(config)
    if kernel_config.sources_path is None:
        raise fail("Falta [core].sources en la configuración.")

    has_invalid_active_source = False
    for source in load_sources(kernel_config.sources_path):
        blockers = source.activation_blockers()
        if source.status is SourceStatus.ACTIVE and blockers:
            has_invalid_active_source = True
            typer.secho(f"✗ {source.source_id}: 'active' con requisitos pendientes:", fg=typer.colors.RED)
            for blocker in blockers:
                typer.echo(f"    - {blocker}")
        else:
            typer.echo(f"· {source.source_id:<28} {source.status:<13} {len(blockers)} requisitos pendientes")
    raise typer.Exit(1 if has_invalid_active_source else 0)


@app.command()
def ingest(
    source_id: str,
    start: Annotated[datetime | None, typer.Option(help="Inicio UTC (ISO 8601).")] = None,
    end: Annotated[datetime | None, typer.Option(help="Fin UTC (ISO 8601).")] = None,
    param: Annotated[list[str], typer.Option(help="Parámetro extra de la fuente, clave=valor.")] = [],  # noqa: B006
    allow_inactive: Annotated[bool, typer.Option(help="Permite fuentes no 'active' (solo desarrollo).")] = False,
    pilot: Annotated[
        str | None, typer.Option(help="Aplica el rectángulo de un piloto de pipeline.toml (p. ej. ecuador).")
    ] = None,
    config: ConfigPath = DEFAULT_CONFIG,
) -> None:
    """Recupera una fuente y la guarda en bronze."""
    kernel, _ = boot(config)
    pilot_params = pipeline_section(config, "pilots", pilot) if pilot else {}
    request = FetchRequest(start=start, end=end, params={**pilot_params, **_parse_params(param)})
    try:
        result = IngestSource(kernel.registry).run(source_id, request, allow_inactive=allow_inactive)
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    typer.echo(
        f"{len(result.artifacts)} artefactos guardados en bronze (contenido retenido: {result.content_retained})."
    )


@app.command()
def process(source_id: str, config: ConfigPath = DEFAULT_CONFIG) -> None:
    """bronze -> silver: parsea, normaliza y valida."""
    kernel, run = boot(config)
    try:
        result = ProcessSource(kernel.registry, run).run(source_id)
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    typer.echo(
        f"{result.rows_written} filas de {result.artifacts_read} artefactos: "
        + ", ".join(f"{dataset_id}={table.row_count}" for dataset_id, table in result.tables.items())
    )


@app.command()
def match(config: ConfigPath = DEFAULT_CONFIG) -> None:
    """silver -> silver: propone pares de sismos que podrían ser el mismo evento en fuentes distintas."""
    kernel, run = boot(config)
    thresholds = pipeline_section(config, "matching", "earthquake")
    try:
        result = MatchEvents(kernel.registry, run, thresholds).run()
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    sources = ", ".join(f"{source_id}={count}" for source_id, count in result.events_by_source.items())
    typer.echo(f"{result.table.row_count} candidatos en {result.table.location} (eventos: {sources}).")


@app.command()
def build(release: str, config: ConfigPath = DEFAULT_CONFIG) -> None:
    """silver -> gold: release inmutable con manifiesto y diccionario de datos."""
    kernel, run = boot(config)
    try:
        manifest = BuildRelease(kernel.registry, run).run(release)
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    for dataset in manifest.datasets:
        typer.echo(
            f"{manifest.release}: {dataset.dataset_id} · {dataset.row_count} filas · sha256 {dataset.sha256[:16]}…"
        )


@app.command()
def query(
    sql: Annotated[str | None, typer.Argument(help="Consulta SQL.")] = None,
    file: Annotated[Path | None, typer.Option("--file", "-f", help="Archivo .sql a ejecutar.")] = None,
    config: ConfigPath = DEFAULT_CONFIG,
) -> None:
    """SQL local sobre las vistas configuradas (physical_events, match_candidates, transformations...)."""
    if (sql is None) == (file is None):
        raise fail("Indica la consulta como argumento o con --file, pero no ambas.")
    statement = sql if sql is not None else file.read_text(encoding="utf-8")  # type: ignore[union-attr]
    kernel, _ = boot(config)
    try:
        rows = kernel.registry.resolve(QueryEngine).query(statement)
    except QueryError as error:
        raise fail(str(error)) from error
    for row in rows:
        typer.echo(json.dumps(row, ensure_ascii=False, default=str))


@catalog_app.command("show")
def catalog_show(config: ConfigPath = DEFAULT_CONFIG) -> None:
    """Muestra el manifiesto de la última release publicada."""
    kernel, _ = boot(config)
    manifest = kernel.registry.resolve(Publisher).latest_manifest()
    if manifest is None:
        raise fail("Aún no hay releases publicadas. Ejecuta `build`.")
    typer.echo(f"Release {manifest.release} · esquema {manifest.schema_version} · pipeline {manifest.pipeline_version}")
    for dataset in manifest.datasets:
        typer.echo(
            f"  {dataset.dataset_id}: {dataset.path} · {dataset.row_count} filas · fuentes {', '.join(dataset.source_ids)}"
        )


register_research_commands(app)
