"""Almacenamiento: artefactos crudos inmutables (bronze) y tablas columnares (silver/gold)."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from hazardcommons_core.domain.records import ArtifactRef, SourceArtifact


@runtime_checkable
class ArtifactStore(Protocol):
    def put(self, artifact: SourceArtifact, *, retain_content: bool) -> ArtifactRef: ...

    def get(self, ref: ArtifactRef) -> bytes: ...

    def list(self, source_id: str) -> Iterator[ArtifactRef]: ...


@dataclass(frozen=True, slots=True)
class TableRef:
    dataset_id: str
    location: str
    sha256: str
    row_count: int
    partition: Mapping[str, str] = field(default_factory=dict)


@runtime_checkable
class TableStore(Protocol):
    def write(
        self,
        dataset_id: str,
        rows: Iterable[Mapping[str, Any]],
        *,
        partition: Mapping[str, str] | None = None,
    ) -> TableRef: ...

    def read(self, ref: TableRef) -> Iterator[Mapping[str, Any]]: ...

    def list(self, dataset_id: str) -> list[TableRef]: ...
