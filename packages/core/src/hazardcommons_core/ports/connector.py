"""Conector de fuente: fetch (red -> bronze), parse (bronze -> registro de fuente) y normalize (-> modelo canónico).

`FetchRequest` interpreta en UTC cualquier fecha sin zona horaria, para que ningún conector compare fechas ingenuas.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Protocol, runtime_checkable

from hazardcommons_core.domain.events import PhysicalEvent
from hazardcommons_core.domain.impacts import ImpactRecord
from hazardcommons_core.domain.records import SourceArtifact, SourceRecord
from hazardcommons_core.domain.sources import Source
from hazardcommons_core.ports.clock import Clock
from hazardcommons_core.ports.http import HttpClient


class SourceSchemaError(ValueError):
    pass


def _as_utc(moment: datetime | None) -> datetime | None:
    if moment is None:
        return None
    return moment.replace(tzinfo=UTC) if moment.tzinfo is None else moment.astimezone(UTC)


@dataclass(frozen=True, slots=True)
class FetchRequest:
    start: datetime | None = None
    end: datetime | None = None
    params: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "start", _as_utc(self.start))
        object.__setattr__(self, "end", _as_utc(self.end))


@dataclass(frozen=True, slots=True)
class RunContext:
    pipeline_version: str
    schema_version: str


@runtime_checkable
class SourceConnector(Protocol):
    @property
    def source(self) -> Source: ...

    def fetch(self, request: FetchRequest, http: HttpClient, clock: Clock) -> Iterator[SourceArtifact]: ...

    def parse(self, artifact: SourceArtifact, run: RunContext) -> Iterator[SourceRecord]: ...

    def normalize(self, record: SourceRecord) -> Iterator[PhysicalEvent | ImpactRecord]: ...
