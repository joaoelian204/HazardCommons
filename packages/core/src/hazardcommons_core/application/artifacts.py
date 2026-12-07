"""Lectura de bronze compartida por los casos de uso: reconstruye artefactos y los convierte en filas de eventos con procedencia."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from hazardcommons_core.application.rows import physical_event_row
from hazardcommons_core.domain.events import PhysicalEvent
from hazardcommons_core.domain.records import ArtifactRef, SourceArtifact
from hazardcommons_core.ports.connector import RunContext, SourceConnector
from hazardcommons_core.ports.storage import ArtifactStore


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


def event_rows(connector: SourceConnector, artifact: SourceArtifact, run: RunContext) -> Iterator[dict[str, Any]]:
    for record in connector.parse(artifact, run):
        for entity in connector.normalize(record):
            if isinstance(entity, PhysicalEvent):
                yield physical_event_row(entity, record.provenance)
