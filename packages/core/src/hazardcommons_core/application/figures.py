"""Caso de uso: extraer las cifras publicadas en los documentos oficiales indexados (situation-reports).

Selecciona PDF por provincia, alcance y fecha, los lee una sola vez aunque varios informes los enlacen, guarda el
documento en bronze con su checksum, obtiene el texto con `DocumentTextExtractor` y las cifras con el
`ReportFigureParser` de la fuente. Cada cifra queda pendiente de revisión humana; un documento ilegible se informa y no
detiene a los demás.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any

from hazardcommons_core.application.lineage import LineageRecorder, silver_path
from hazardcommons_core.application.process import NothingToProcessError, ValidationFailedError
from hazardcommons_core.application.rows import reported_figure_row
from hazardcommons_core.domain.contracts import REPORTED_FIGURES, SITUATION_REPORTS
from hazardcommons_core.domain.figures import ReportedFigure
from hazardcommons_core.domain.records import SourceArtifact
from hazardcommons_core.domain.values import Measured, ValueStatus, sha256_hex
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.catalog import SourceCatalog
from hazardcommons_core.ports.clock import Clock
from hazardcommons_core.ports.connector import RunContext
from hazardcommons_core.ports.documents import DocumentExtractionError, DocumentTextExtractor, ReportFigureParser
from hazardcommons_core.ports.http import HttpClient, HttpStatusError
from hazardcommons_core.ports.storage import ArtifactStore, TableStore
from hazardcommons_core.ports.validation import Validator

EXTRACTABLE_FORMATS = frozenset({"pdf"})


def _comparable(text: str | None) -> str:
    return unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().casefold()


@dataclass(frozen=True, slots=True)
class DocumentSelection:
    province: str | None = None
    territorial_scope: str | None = None
    since: date | None = None
    limit: int = 20
    refresh: bool = False


@dataclass(frozen=True, slots=True)
class ExtractionResult:
    documents_read: int
    documents_skipped: int
    figures_written: int
    documents_without_figures: tuple[str, ...] = ()
    failures: tuple[tuple[str, str], ...] = field(default_factory=tuple)


class ExtractReportFigures:
    def __init__(self, registry: Registry, run: RunContext, *, documents_source_id: str) -> None:
        self._registry = registry
        self._run = run
        self._documents_source_id = documents_source_id

    def run(self, selection: DocumentSelection) -> ExtractionResult:
        tables = self._registry.resolve(TableStore)
        candidates = self._select(tables, selection)
        if not candidates:
            raise NothingToProcessError(
                "Ningún informe indexado cumple el filtro. Ejecuta `ingest`/`process` de la SNGR."
            )

        already_extracted = {part.partition.get("document_key") for part in tables.list(silver_path(REPORTED_FIGURES))}
        pending = [row for row in candidates if selection.refresh or _document_key(row) not in already_extracted]
        lineage = LineageRecorder(self._registry, self._run)
        transformation = lineage.start(
            "extract_report_figures",
            {"province": selection.province, "scope": selection.territorial_scope, "since": str(selection.since)},
            [_document_key(row) for row in pending],
        )

        written, without_figures, failures, outputs = 0, [], [], []
        for report in pending:
            try:
                rows = self._extract(report, transformation.transformation_id)
            except (DocumentExtractionError, HttpStatusError) as error:
                failures.append((report["document_url"], str(error)))
                continue
            if not rows:
                without_figures.append(report["document_url"])
                continue
            validation = self._registry.resolve(Validator).validate(REPORTED_FIGURES, rows)
            if not validation.passed:
                raise ValidationFailedError(validation)
            table = tables.write(silver_path(REPORTED_FIGURES), rows, partition={"document_key": _document_key(report)})
            written += table.row_count
            outputs.append(table.sha256)

        lineage.finish(
            transformation, outputs, f"{written} cifras de {len(pending)} documentos; {len(failures)} fallos"
        )
        return ExtractionResult(
            documents_read=len(pending) - len(failures),
            documents_skipped=len(candidates) - len(pending),
            figures_written=written,
            documents_without_figures=tuple(without_figures),
            failures=tuple(failures),
        )

    def _select(self, tables: TableStore, selection: DocumentSelection) -> list[dict[str, Any]]:
        latest_by_url: dict[str, dict[str, Any]] = {}
        for part in tables.list(silver_path(SITUATION_REPORTS)):
            for row in tables.read(part):
                if row["document_format"] not in EXTRACTABLE_FORMATS:
                    continue
                if selection.province and _comparable(row["province"]) != _comparable(selection.province):
                    continue
                if selection.territorial_scope and row["territorial_scope"] != selection.territorial_scope:
                    continue
                if selection.since and (row["period_end"] is None or row["period_end"] < selection.since):
                    continue
                previous = latest_by_url.get(row["document_url"])
                if previous is None or (row["report_number"] or 0) > (previous["report_number"] or 0):
                    latest_by_url[row["document_url"]] = dict(row)
        ordered = sorted(latest_by_url.values(), key=lambda row: row["period_end"] or date.min, reverse=True)
        return ordered[: selection.limit]

    def _extract(self, report: dict[str, Any], transformation_id: str) -> list[dict[str, Any]]:
        response = self._registry.resolve(HttpClient).get(report["document_url"])
        extracted_at = self._registry.resolve(Clock).now()
        artifact = SourceArtifact.from_bytes(
            source_id=self._documents_source_id,
            url=report["document_url"],
            retrieved_at=extracted_at,
            content=response.content,
            media_type=response.media_type,
            http_status=response.status,
        )
        documents_source = self._registry.resolve(SourceCatalog).get(self._documents_source_id)
        self._registry.resolve(ArtifactStore).put(artifact, retain_content=documents_source.may_store_raw)

        pages = self._registry.resolve(DocumentTextExtractor).extract_pages(response.content)
        parsed = self._registry.resolve(ReportFigureParser).parse(pages)
        return [
            reported_figure_row(
                ReportedFigure(
                    figure_id=sha256_hex(
                        f"{report['document_id']}|{figure.territory}|{figure.indicator}".encode()
                        if figure.territory
                        else f"{report['document_id']}|{figure.indicator}".encode()
                    )[:16],
                    document_id=report["document_id"],
                    indicator=figure.indicator,
                    indicator_label=figure.indicator_label,
                    measurement=Measured(
                        Decimal(figure.value),
                        ValueStatus.ESTIMATED_BY_SOURCE if figure.is_estimate else ValueStatus.REPORTED,
                        figure.unit,
                    ),
                    page_number=figure.page_number,
                    evidence=figure.evidence,
                    territory=figure.territory or report["territory"],
                    province=report["province"],
                    territorial_scope=figure.territorial_scope or report["territorial_scope"],
                    period_start=report["period_start"],
                    period_end=report["period_end"],
                    source_note=figure.source_note,
                ),
                document_url=report["document_url"],
                document_sha256=artifact.sha256,
                extracted_at=extracted_at,
                transformation_id=transformation_id,
            )
            for figure in parsed
        ]


def _document_key(report: dict[str, Any]) -> str:
    return sha256_hex(report["document_url"].encode())[:16]
