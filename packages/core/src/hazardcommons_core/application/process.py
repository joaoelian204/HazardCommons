"""Caso de uso bronze -> silver: parsea, normaliza, enruta cada entidad a su dataset y valida antes de escribir.

Conserva la última versión de cada registro (eventos) o de cada periodo (series) y registra la transformación.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Any

from hazardcommons_core.application.artifacts import ROW_KEY_BY_DATASET, dataset_rows, load_artifact, readable_artifacts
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
    tables: dict[str, TableRef]
    transformation_id: str

    @property
    def rows_written(self) -> int:
        return sum(table.row_count for table in self.tables.values())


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

        latest_rows: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
        for ref in artifacts:
            for dataset_id, row in dataset_rows(connector, load_artifact(store, ref), self._run):
                latest_rows[dataset_id][row[ROW_KEY_BY_DATASET[dataset_id]]] = row

        validator = self._registry.resolve(Validator)
        reports = {
            dataset_id: validator.validate(dataset_id, list(rows.values())) for dataset_id, rows in latest_rows.items()
        }
        for report in reports.values():
            if not report.passed:
                raise ValidationFailedError(report)

        table_store = self._registry.resolve(TableStore)
        tables = {
            dataset_id: table_store.write(
                silver_path(dataset_id), list(rows.values()), partition={"source_id": source_id}
            )
            for dataset_id, rows in latest_rows.items()
        }
        lineage.finish(
            pending,
            [table.sha256 for table in tables.values()],
            "; ".join(f"{dataset_id}: {summarize(report)}" for dataset_id, report in reports.items()) or "sin filas",
        )
        return ProcessResult(source_id, len(artifacts), tables, pending.transformation_id)
