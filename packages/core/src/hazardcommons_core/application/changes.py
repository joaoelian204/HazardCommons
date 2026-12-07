"""Caso de uso: historial de correcciones publicadas por la fuente.

Recorre bronze en orden cronológico y compara cada registro con su versión anterior. Los cambios se atribuyen
siempre a la fuente. Que un registro no aparezca en una recuperación posterior no se interpreta como borrado,
porque las ventanas de consulta pueden diferir.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from hazardcommons_core.application.artifacts import event_rows, load_artifact, readable_artifacts
from hazardcommons_core.application.diffing import changed_fields
from hazardcommons_core.application.lineage import LineageRecorder, silver_path, summarize
from hazardcommons_core.application.process import NothingToProcessError, ValidationFailedError
from hazardcommons_core.application.rows import to_json
from hazardcommons_core.domain.contracts import SOURCE_RECORD_CHANGES
from hazardcommons_core.domain.values import sha256_hex
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.connector import RunContext
from hazardcommons_core.ports.storage import ArtifactStore, TableRef, TableStore
from hazardcommons_core.ports.validation import Validator

RETRIEVAL_METADATA_FIELDS = frozenset(
    {"retrieved_at", "source_file_sha256", "pipeline_version", "schema_version", "source_published_at"}
)
SOURCE_ATTRIBUTION = "source"


@dataclass(frozen=True, slots=True)
class ChangesResult:
    source_id: str
    artifacts_read: int
    records_tracked: int
    changes_found: int
    table: TableRef | None


class TrackSourceChanges:
    def __init__(self, registry: Registry, run: RunContext) -> None:
        self._registry = registry
        self._run = run

    def run(self, source_id: str) -> ChangesResult:
        connector = self._registry.connector(source_id)
        store = self._registry.resolve(ArtifactStore)
        artifacts = readable_artifacts(store, source_id)
        if not artifacts:
            raise NothingToProcessError(f"No hay artefactos retenidos para '{source_id}'. Ejecuta `ingest` primero.")

        lineage = LineageRecorder(self._registry, self._run)
        pending = lineage.start("track_source_changes", {"source_id": source_id}, [ref.sha256 for ref in artifacts])

        previous_by_record_id: dict[str, dict[str, Any]] = {}
        change_rows: list[dict[str, Any]] = []
        for ref in artifacts:
            for row in event_rows(connector, load_artifact(store, ref), self._run):
                record_id = row["source_record_id"]
                if previous := previous_by_record_id.get(record_id):
                    change_rows += self._change_rows(source_id, previous, row, pending.transformation_id)
                previous_by_record_id[record_id] = row

        if not change_rows:
            lineage.finish(pending, [], "sin cambios detectados")
            return ChangesResult(source_id, len(artifacts), len(previous_by_record_id), 0, None)

        report = self._registry.resolve(Validator).validate(SOURCE_RECORD_CHANGES, change_rows)
        if not report.passed:
            raise ValidationFailedError(report)
        table = self._registry.resolve(TableStore).write(
            silver_path(SOURCE_RECORD_CHANGES), change_rows, partition={"source_id": source_id}
        )
        lineage.finish(pending, [table.sha256], summarize(report))
        return ChangesResult(source_id, len(artifacts), len(previous_by_record_id), len(change_rows), table)

    @staticmethod
    def _change_rows(
        source_id: str, previous: dict[str, Any], current: dict[str, Any], transformation_id: str
    ) -> list[dict[str, Any]]:
        retrieved_before: datetime = previous["retrieved_at"]
        retrieved_after: datetime = current["retrieved_at"]
        return [
            {
                "change_id": sha256_hex(
                    f"{source_id}|{current['source_record_id']}|{change.field}|{retrieved_after.isoformat()}".encode()
                )[:16],
                "source_id": source_id,
                "source_record_id": current["source_record_id"],
                "field": change.field,
                "value_before": to_json(change.before),
                "value_after": to_json(change.after),
                "retrieved_before": retrieved_before,
                "retrieved_after": retrieved_after,
                "attributed_to": SOURCE_ATTRIBUTION,
                "transformation_id": transformation_id,
            }
            for change in changed_fields(previous, current, RETRIEVAL_METADATA_FIELDS)
        ]
