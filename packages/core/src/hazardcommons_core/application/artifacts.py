"""Lectura de bronze compartida por los casos de uso: reconstruye artefactos y enruta cada entidad normalizada a su dataset."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from hazardcommons_core.application.rows import (
    physical_event_row,
    series_observation_row,
    situation_report_row,
    territorial_unit_row,
)
from hazardcommons_core.domain.contracts import (
    PHYSICAL_EVENTS,
    SERIES_OBSERVATIONS,
    SITUATION_REPORTS,
    TERRITORIAL_UNITS,
)
from hazardcommons_core.domain.documents import SituationReport
from hazardcommons_core.domain.events import PhysicalEvent
from hazardcommons_core.domain.records import ArtifactRef, SourceArtifact
from hazardcommons_core.domain.series import SeriesObservation
from hazardcommons_core.domain.territory import TerritorialUnit
from hazardcommons_core.ports.connector import RunContext, SourceConnector
from hazardcommons_core.ports.storage import ArtifactStore

ROW_KEY_BY_DATASET = {
    PHYSICAL_EVENTS: "source_record_id",
    SERIES_OBSERVATIONS: "observation_id",
    SITUATION_REPORTS: "document_id",
    TERRITORIAL_UNITS: "unit_id",
}


def readable_artifacts(store: ArtifactStore, source_id: str) -> list[ArtifactRef]:
    refs = [ref for ref in store.list(source_id) if ref.content_retained]
    return sorted(refs, key=lambda ref: ref.retrieved_at)


def load_artifact(store: ArtifactStore, ref: ArtifactRef) -> SourceArtifact:
    return SourceArtifact(
        source_id=ref.source_id,
        url=ref.url or "",
        retrieved_at=ref.retrieved_at,
        content=store.get(ref),
        sha256=ref.sha256,
    )


def dataset_rows(
    connector: SourceConnector, artifact: SourceArtifact, run: RunContext
) -> Iterator[tuple[str, dict[str, Any]]]:
    for record in connector.parse(artifact, run):
        for entity in connector.normalize(record):
            match entity:
                case PhysicalEvent():
                    yield PHYSICAL_EVENTS, physical_event_row(entity, record.provenance)
                case SeriesObservation():
                    yield SERIES_OBSERVATIONS, series_observation_row(entity, record.provenance)
                case SituationReport():
                    yield SITUATION_REPORTS, situation_report_row(entity, record.provenance)
                case TerritorialUnit():
                    yield TERRITORIAL_UNITS, territorial_unit_row(entity, record.provenance)


def event_rows(connector: SourceConnector, artifact: SourceArtifact, run: RunContext) -> Iterator[dict[str, Any]]:
    yield from (row for dataset_id, row in dataset_rows(connector, artifact, run) if dataset_id == PHYSICAL_EVENTS)
