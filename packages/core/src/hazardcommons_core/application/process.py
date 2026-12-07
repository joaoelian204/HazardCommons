"""Caso de uso bronze -> silver: parsea, normaliza y valida; solo escribe silver si la validación pasa, y registra la transformación."""

from __future__ import annotations

from dataclasses import dataclass

from hazardcommons_core.application.lineage import LineageRecorder, silver_path, summarize
from hazardcommons_core.application.rows import physical_event_row
from hazardcommons_core.domain.contracts import PHYSICAL_EVENTS
from hazardcommons_core.domain.events import PhysicalEvent
from hazardcommons_core.domain.records import ArtifactRef, SourceArtifact, SourceRecord
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.connector import RunContext, SourceConnector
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
        readable_refs = [ref for ref in store.list(source_id) if ref.content_retained]
        if not readable_refs:
            raise NothingToProcessError(
                f"No hay artefactos con contenido retenido para '{source_id}'. Ejecuta `ingest` primero."
            )

        lineage = LineageRecorder(self._registry, self._run)
        pending = lineage.start("process_source", {"source_id": source_id}, [ref.sha256 for ref in readable_refs])

        latest_record_by_id: dict[str, SourceRecord] = {}
        for ref in readable_refs:
            for record in connector.parse(self._load_artifact(store, ref), self._run):
                latest_record_by_id[record.source_record_id] = record

        rows = [
            physical_event_row(event, record.provenance)
            for record in latest_record_by_id.values()
            for event in self._physical_events(connector, record)
        ]
        report = self._registry.resolve(Validator).validate(PHYSICAL_EVENTS, rows)
        if not report.passed:
            raise ValidationFailedError(report)

        table = self._registry.resolve(TableStore).write(
            SILVER_PHYSICAL_EVENTS, rows, partition={"source_id": source_id}
        )
        lineage.finish(pending, [table.sha256], summarize(report))
        return ProcessResult(source_id, len(readable_refs), table, report, pending.transformation_id)

    @staticmethod
    def _load_artifact(store: ArtifactStore, ref: ArtifactRef) -> SourceArtifact:
        return SourceArtifact(
            source_id=ref.source_id,
            url=ref.url or "",
            retrieved_at=ref.retrieved_at,
            content=store.get(ref),
            sha256=ref.sha256,
        )

    @staticmethod
    def _physical_events(connector: SourceConnector, record: SourceRecord) -> list[PhysicalEvent]:
        return [entity for entity in connector.normalize(record) if isinstance(entity, PhysicalEvent)]
