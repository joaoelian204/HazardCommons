"""Capas bronze: artefactos de fuente y registros de fuente."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from hazardcommons_core.domain.provenance import Provenance
from hazardcommons_core.domain.values import sha256_hex


@dataclass(frozen=True, slots=True)
class SourceArtifact:
    """Bytes exactos obtenidos de una fuente. Nunca se modifican.

    TODO(fase-1): para artefactos grandes, añadir una variante en streaming
    en lugar de cargar ``content`` completo en memoria.
    """

    source_id: str
    url: str
    retrieved_at: datetime
    content: bytes
    sha256: str
    media_type: str | None = None
    http_status: int | None = None
    request_params: Mapping[str, str] = field(default_factory=dict)

    @classmethod
    def from_bytes(
        cls, *, source_id: str, url: str, retrieved_at: datetime, content: bytes, **extra: Any
    ) -> SourceArtifact:
        return cls(
            source_id=source_id,
            url=url,
            retrieved_at=retrieved_at,
            content=content,
            sha256=sha256_hex(content),
            **extra,
        )


@dataclass(frozen=True, slots=True)
class ArtifactRef:
    """Referencia opaca a un artefacto guardado por un ``ArtifactStore``."""

    source_id: str
    sha256: str
    retrieved_at: datetime
    content_retained: bool
    location: str | None = None
    url: str | None = None


@dataclass(frozen=True, slots=True)
class SourceRecord:
    """Un registro tal como lo representa el proveedor, con sus valores originales."""

    source_record_key: str
    source_id: str
    source_record_id: str
    payload: Mapping[str, Any]
    provenance: Provenance
