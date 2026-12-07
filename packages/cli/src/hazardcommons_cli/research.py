"""Comandos de análisis: correcciones de la fuente, comparación de releases, citas, revisión humana y fases ENSO."""

from __future__ import annotations

import json
from enum import StrEnum
from typing import Annotated

import typer

from hazardcommons_cli.session import DEFAULT_CONFIG, EXPECTED_ERRORS, ConfigPath, boot, fail, pipeline_section
from hazardcommons_core.application import (
    CiteRelease,
    ClassifyEnsoPhases,
    CompareReleases,
    ReviewMatch,
    TrackSourceChanges,
)
from hazardcommons_core.application.compare import KEY_BY_DATASET
from hazardcommons_core.domain import MatchDecision
from hazardcommons_core.domain.contracts import PHYSICAL_EVENTS


class CitationFormat(StrEnum):
    TEXT = "text"
    BIBTEX = "bibtex"


class HumanDecision(StrEnum):
    CONFIRMED = "confirmed"
    REJECTED = "rejected"


def changes(source_id: str, config: ConfigPath = DEFAULT_CONFIG) -> None:
    """Detecta correcciones publicadas por la fuente entre recuperaciones del mismo registro."""
    kernel, run = boot(config)
    try:
        result = TrackSourceChanges(kernel.registry, run).run(source_id)
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    location = result.table.location if result.table else "sin cambios que escribir"
    typer.echo(
        f"{result.changes_found} cambios en {result.records_tracked} registros "
        f"({result.artifacts_read} recuperaciones) · {location}"
    )


def diff(
    release_before: str,
    release_after: str,
    dataset: Annotated[str, typer.Option(help=f"Uno de: {', '.join(KEY_BY_DATASET)}.")] = PHYSICAL_EVENTS,
    limit: Annotated[int, typer.Option(help="Máximo de registros modificados a mostrar.")] = 20,
    config: ConfigPath = DEFAULT_CONFIG,
) -> None:
    """Compara dos releases: registros añadidos, eliminados y campos modificados."""
    kernel, _ = boot(config)
    try:
        result = CompareReleases(kernel.registry).run(release_before, release_after, dataset)
    except (*EXPECTED_ERRORS, LookupError) as error:
        raise fail(str(error)) from error
    row_diff = result.diff
    typer.echo(
        f"{result.dataset_id}: {release_before} → {release_after} · +{len(row_diff.added)} añadidos · "
        f"-{len(row_diff.removed)} eliminados · ~{len(row_diff.modified)} modificados"
    )
    for record in row_diff.modified[:limit]:
        fields = {change.field: [change.before, change.after] for change in record.changes}
        typer.echo(json.dumps({"key": record.key, "changes": fields}, ensure_ascii=False, default=str))


def cite(
    release: Annotated[str | None, typer.Option(help="Release a citar; por defecto la última.")] = None,
    output_format: Annotated[CitationFormat, typer.Option("--format", help="text o bibtex.")] = CitationFormat.TEXT,
    config: ConfigPath = DEFAULT_CONFIG,
) -> None:
    """Genera las citas de la release y de cada fuente usada, solo con metadatos verificados."""
    kernel, _ = boot(config)
    try:
        citations = CiteRelease(kernel.registry).run(release)
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    for citation in citations:
        typer.echo(citation.bibtex if output_format is CitationFormat.BIBTEX else f"- {citation.text}")
    if any(citation.pending_verification for citation in citations):
        typer.secho(
            "Hay atribuciones o términos pendientes de verificar en sources.toml.", fg=typer.colors.YELLOW, err=True
        )


def review(
    candidate_id: str,
    decision: Annotated[HumanDecision, typer.Option(help="confirmed o rejected.")],
    reviewer: Annotated[str, typer.Option(help="Quién revisa.")],
    reason: Annotated[str, typer.Option(help="Evidencia o motivo de la decisión.")],
    config: ConfigPath = DEFAULT_CONFIG,
) -> None:
    """Registra la revisión humana de un candidato de emparejamiento."""
    kernel, _ = boot(config)
    try:
        result = ReviewMatch(kernel.registry).run(candidate_id, MatchDecision(decision.value), reviewer, reason)
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    typer.echo(f"Revisión {result.review_id}: {result.candidate_id} → {result.decision}")


def enso(config: ConfigPath = DEFAULT_CONFIG) -> None:
    """Clasifica cada trimestre del ONI en El Niño, La Niña o neutral (valor derivado, regla en pipeline.toml)."""
    kernel, run = boot(config)
    try:
        result = ClassifyEnsoPhases(kernel.registry, run, pipeline_section(config, "enso")).run()
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    latest = result.latest
    provisional = " (provisional)" if latest["is_provisional"] == "true" else ""
    typer.echo(
        f"{result.seasons} trimestres clasificados · último: {latest['season_id']} ONI {latest['oni_anomaly']:+.2f} °C → "
        f"{latest['phase']}{provisional}, intensidad {latest['strength'] or '—'}, "
        f"{latest['consecutive_seasons']} trimestres seguidos"
    )


def register_research_commands(app: typer.Typer) -> None:
    for command in (changes, diff, cite, review, enso):
        app.command()(command)
