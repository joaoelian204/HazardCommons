"""Caso de uso bronze -> silver: parsea, normaliza y valida; conserva la última versión de cada registro y registra la transformación."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from hazardcommons_core.application.artifacts import event_rows, load_artifact, readable_artifacts
from hazardcommons_core.application.lineage import LineageRecorder, silver_path, summarize
from hazardcommons_core.domain.contracts import PHYSICAL_EVENTS
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.connector import RunContext
from hazardcommons_core.ports.storage import ArtifactStore, TableRef, TableStore
from hazardcommons_core.ports.validation import ValidationReport, Validator

SILVER_PHYSICAL_EVENTS = silver_path(PHYSICAL_EVENTS)


class NothingToProcessError(LookupError):
    pass


class ValidationFailedError(ValueError):
    def __init__(self, report: ValidationReport) -> None:
        failed_rules = ", ".join(sorted({issue.rule for issue in report.issues}))
        super().__init__(f"La validación de '{report.dataset_id}' falló: {failed_rules}")
        self.report = report


@dataclass(frozen=True, slots=True)
class ProcessResult:
    source_id: str
    artifacts_read: int
    table: TableRef
    report: ValidationReport
    transformation_id: str


class ProcessSource:
    def __init__(self, registry: Registry, run: RunContext) -> None:
        self._registry = registry
        self._run = run

    def run(self, source_id: str) -> ProcessResult:
        connector = self._registry.connector(source_id)
        store = self._registry.resolve(ArtifactStore)
        artifacts = readable_artifacts(store, source_id)
        if not artifacts:
            raise NothingToProcessError(
                f"No hay artefactos con contenido retenido para '{source_id}'. Ejecuta `ingest` primero."
            )

        lineage = LineageRecorder(self._registry, self._run)
        pending = lineage.start("process_source", {"source_id": source_id}, [ref.sha256 for ref in artifacts])

        latest_row_by_record_id: dict[str, dict[str, Any]] = {}
        for ref in artifacts:
            for row in event_rows(connector, load_artifact(store, ref), self._run):
                latest_row_by_record_id[row["source_record_id"]] = row

        rows = list(latest_row_by_record_id.values())
        report = self._registry.resolve(Validator).validate(PHYSICAL_EVENTS, rows)
        if not report.passed:
            raise ValidationFailedError(report)

        table = self._registry.resolve(TableStore).write(
            SILVER_PHYSICAL_EVENTS, rows, partition={"source_id": source_id}
        )
        lineage.finish(pending, [table.sha256], summarize(report))
        return ProcessResult(source_id, len(artifacts), table, report, pending.transformation_id)
