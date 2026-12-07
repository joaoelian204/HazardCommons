"""Comandos de cifras oficiales: extraer las cifras de los informes indexados y revisarlas contra el documento."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Annotated

import typer

from hazardcommons_cli.session import DEFAULT_CONFIG, EXPECTED_ERRORS, ConfigPath, boot, fail, pipeline_section
from hazardcommons_core.application import DocumentSelection, ExtractReportFigures, ReviewFigure
from hazardcommons_core.domain import MatchDecision

figures_app = typer.Typer(
    help="Cifras publicadas en documentos oficiales (afectados, viviendas, vías...).", no_args_is_help=True
)


class HumanDecision(StrEnum):
    CONFIRMED = "confirmed"
    REJECTED = "rejected"


@figures_app.command("extract")
def extract_figures(
    province: Annotated[str | None, typer.Option(help="Provincia (p. ej. Manabí).")] = None,
    scope: Annotated[str | None, typer.Option(help="nacional, provincial o local.")] = None,
    since: Annotated[datetime | None, typer.Option(help="Solo informes con corte desde esta fecha.")] = None,
    limit: Annotated[int, typer.Option(help="Máximo de documentos, del más reciente al más antiguo.")] = 20,
    refresh: Annotated[bool, typer.Option(help="Vuelve a leer documentos ya extraídos.")] = False,
    config: ConfigPath = DEFAULT_CONFIG,
) -> None:
    """Lee los PDF de los informes indexados y extrae sus cifras, pendientes de revisión humana."""
    kernel, run = boot(config)
    documents_source_id = pipeline_section(config, "figures")["documents_source_id"]
    selection = DocumentSelection(province, scope, since.date() if since else None, limit, refresh)
    try:
        result = ExtractReportFigures(kernel.registry, run, documents_source_id=documents_source_id).run(selection)
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    typer.echo(
        f"{result.figures_written} cifras de {result.documents_read} documentos "
        f"({result.documents_skipped} ya extraídos, {len(result.documents_without_figures)} sin cifras reconocibles)."
    )
    for url, reason in result.failures:
        typer.secho(f"  no se pudo leer {url}: {reason}", fg=typer.colors.YELLOW, err=True)


@figures_app.command("review")
def review_figure(
    figure_id: str,
    decision: Annotated[HumanDecision, typer.Option(help="confirmed o rejected.")],
    reviewer: Annotated[str, typer.Option(help="Quién revisó contra el PDF.")],
    reason: Annotated[str, typer.Option(help="Evidencia o motivo.")],
    config: ConfigPath = DEFAULT_CONFIG,
) -> None:
    """Registra la revisión humana de una cifra comparándola con el documento original."""
    kernel, _ = boot(config)
    try:
        result = ReviewFigure(kernel.registry).run(figure_id, MatchDecision(decision.value), reviewer, reason)
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    typer.echo(f"Revisión {result.review_id}: cifra {result.subject_id} → {result.decision}")
