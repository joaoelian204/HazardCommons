"""CLI de HazardCommons: adaptador de entrada que solo arranca el kernel, invoca casos de uso y muestra resultados."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Annotated, Any

import typer

from hazardcommons_core.application import (
    BuildRelease,
    IngestSource,
    MatchEvents,
    NothingToProcessError,
    ProcessSource,
    SourceNotIngestibleError,
    ValidationFailedError,
)
from hazardcommons_core.config import KernelConfig, load_sources
from hazardcommons_core.domain import SourceStatus
from hazardcommons_core.kernel import Kernel, KernelError
from hazardcommons_core.ports import (
    FetchRequest,
    HttpStatusError,
    Publisher,
    QueryEngine,
    ReleaseExistsError,
    RunContext,
    SourceSchemaError,
)

app = typer.Typer(help="HazardCommons: datos de amenazas naturales con procedencia verificable.", no_args_is_help=True)
plugins_app = typer.Typer(help="Plugins acoplados al core.", no_args_is_help=True)
sources_app = typer.Typer(help="Registro de fuentes.", no_args_is_help=True)
catalog_app = typer.Typer(help="Catálogo de releases publicadas.", no_args_is_help=True)
app.add_typer(plugins_app, name="plugins")
app.add_typer(sources_app, name="sources")
app.add_typer(catalog_app, name="catalog")

ConfigPath = Annotated[Path, typer.Option("--config", "-c", help="Archivo de configuración.")]
DEFAULT_CONFIG = Path("hazardcommons.toml")
EXPECTED_ERRORS = (
    KernelError,
    SourceNotIngestibleError,
    NothingToProcessError,
    ValidationFailedError,
    ReleaseExistsError,
    HttpStatusError,
    SourceSchemaError,
)


def _fail(message: str) -> typer.Exit:
    typer.secho(message, fg=typer.colors.RED, err=True)
    return typer.Exit(1)


def _boot(config_path: Path) -> tuple[Kernel, RunContext]:
    config = KernelConfig.from_toml(config_path)
    try:
        kernel = Kernel.boot(config)
    except KernelError as error:
        raise _fail(str(error)) from error
    return kernel, RunContext(config.pipeline_version, config.schema_version)


def _pipeline_section(config_path: Path, *keys: str) -> dict[str, Any]:
    section: Any = KernelConfig.from_toml(config_path).pipeline
    for key in keys:
        section = section.get(key) if isinstance(section, dict) else None
    if not isinstance(section, dict):
        raise _fail(f"Falta la sección [{'.'.join(keys)}] en la configuración del pipeline.")
    return section


def _parse_params(raw_params: list[str]) -> dict[str, str]:
    malformed = [param for param in raw_params if "=" not in param]
    if malformed:
        raise _fail(f"Parámetros mal formados (usa clave=valor): {malformed}")
    return dict(param.split("=", 1) for param in raw_params)


@plugins_app.command("list")
def plugins_list(config: ConfigPath = DEFAULT_CONFIG) -> None:
    """Muestra los plugins acoplados y qué puerto o conector provee cada uno."""
    kernel, _ = _boot(config)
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
        raise _fail("Falta [core].sources en la configuración.")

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
    kernel, _ = _boot(config)
    pilot_params = _pipeline_section(config, "pilots", pilot) if pilot else {}
    request = FetchRequest(start=start, end=end, params={**pilot_params, **_parse_params(param)})
    try:
        result = IngestSource(kernel.registry).run(source_id, request, allow_inactive=allow_inactive)
    except EXPECTED_ERRORS as error:
        raise _fail(str(error)) from error
    typer.echo(
        f"{len(result.artifacts)} artefactos guardados en bronze (contenido retenido: {result.content_retained})."
    )


@app.command()
def process(source_id: str, config: ConfigPath = DEFAULT_CONFIG) -> None:
    """bronze -> silver: parsea, normaliza y valida."""
    kernel, run = _boot(config)
    try:
        result = ProcessSource(kernel.registry, run).run(source_id)
    except EXPECTED_ERRORS as error:
        raise _fail(str(error)) from error
    typer.echo(
        f"{result.table.row_count} eventos escritos en {result.table.location} ({result.artifacts_read} artefactos leídos)."
    )


@app.command()
def match(config: ConfigPath = DEFAULT_CONFIG) -> None:
    """silver -> silver: propone pares de sismos que podrían ser el mismo evento en fuentes distintas."""
    kernel, run = _boot(config)
    thresholds = _pipeline_section(config, "matching", "earthquake")
    try:
        result = MatchEvents(kernel.registry, run, thresholds).run()
    except EXPECTED_ERRORS as error:
        raise _fail(str(error)) from error
    sources = ", ".join(f"{source_id}={count}" for source_id, count in result.events_by_source.items())
    typer.echo(f"{result.table.row_count} candidatos en {result.table.location} (eventos: {sources}).")


@app.command()
def build(release: str, config: ConfigPath = DEFAULT_CONFIG) -> None:
    """silver -> gold: release inmutable con manifiesto y diccionario de datos."""
    kernel, run = _boot(config)
    try:
        manifest = BuildRelease(kernel.registry, run).run(release)
    except EXPECTED_ERRORS as error:
        raise _fail(str(error)) from error
    for dataset in manifest.datasets:
        typer.echo(
            f"{manifest.release}: {dataset.dataset_id} · {dataset.row_count} filas · sha256 {dataset.sha256[:16]}…"
        )


@app.command()
def query(sql: str, config: ConfigPath = DEFAULT_CONFIG) -> None:
    """SQL local sobre las vistas `physical_events` (gold) y `silver_physical_events`."""
    kernel, _ = _boot(config)
    for row in kernel.registry.resolve(QueryEngine).query(sql):
        typer.echo(json.dumps(row, ensure_ascii=False, default=str))


@catalog_app.command("show")
def catalog_show(config: ConfigPath = DEFAULT_CONFIG) -> None:
    """Muestra el manifiesto de la última release publicada."""
    kernel, _ = _boot(config)
    manifest = kernel.registry.resolve(Publisher).latest_manifest()
    if manifest is None:
        raise _fail("Aún no hay releases publicadas. Ejecuta `build`.")
    typer.echo(f"Release {manifest.release} · esquema {manifest.schema_version} · pipeline {manifest.pipeline_version}")
    for dataset in manifest.datasets:
        typer.echo(
            f"  {dataset.dataset_id}: {dataset.path} · {dataset.row_count} filas · fuentes {', '.join(dataset.source_ids)}"
        )
