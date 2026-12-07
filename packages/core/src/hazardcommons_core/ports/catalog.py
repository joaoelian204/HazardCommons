"""Catálogo de fuentes registradas (sources.toml)."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from hazardcommons_core.domain.sources import Source


@runtime_checkable
class SourceCatalog(Protocol):
    def get(self, source_id: str) -> Source: ...

    def all(self) -> tuple[Source, ...]: ...
