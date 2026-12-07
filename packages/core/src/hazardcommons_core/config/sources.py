"""Carga del registro de fuentes (config/sources.toml)."""

from __future__ import annotations

import tomllib
from collections.abc import Iterable
from datetime import date
from pathlib import Path
from typing import Any

from hazardcommons_core.domain.sources import AccessMethod, Permission, Source, SourceStatus


def _source_from_dict(raw: dict[str, Any]) -> Source:
    data = dict(raw)
    data["access_method"] = AccessMethod(data["access_method"])
    data["status"] = SourceStatus(data.get("status", SourceStatus.CANDIDATE))
    data["raw_retention"] = Permission(data.get("raw_retention", Permission.UNKNOWN))
    data["redistribution"] = Permission(data.get("redistribution", Permission.UNKNOWN))
    data["known_limitations"] = tuple(data.get("known_limitations", ()))
    for key in ("coverage_start", "coverage_end"):
        if isinstance(data.get(key), str):
            data[key] = date.fromisoformat(data[key])
    return Source(**data)


def load_sources(path: Path) -> tuple[Source, ...]:
    raw = tomllib.loads(path.read_text(encoding="utf-8"))
    sources = tuple(_source_from_dict(item) for item in raw.get("sources", []))
    ids = [s.source_id for s in sources]
    duplicates = {i for i in ids if ids.count(i) > 1}
    if duplicates:
        raise ValueError(f"source_id duplicados en {path}: {sorted(duplicates)}")
    return sources


class InMemorySourceCatalog:
    """Implementación de ``SourceCatalog`` que el kernel enlaza desde la configuración."""

    def __init__(self, sources: Iterable[Source]) -> None:
        self._sources = {s.source_id: s for s in sources}

    def get(self, source_id: str) -> Source:
        try:
            return self._sources[source_id]
        except KeyError:
            raise KeyError(f"La fuente '{source_id}' no está en el registro de fuentes.") from None

    def all(self) -> tuple[Source, ...]:
        return tuple(self._sources.values())
