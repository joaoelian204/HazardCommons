"""Campos de procedencia que acompañan a cada registro ingerido."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Provenance:
    source_id: str
    source_record_id: str
    retrieved_at: datetime
    pipeline_version: str
    schema_version: str
    source_record_url: str | None = None
    source_dataset: str | None = None
    # Nunca se inventa: si la fuente no la publica, queda en None.
    source_published_at: datetime | None = None
    source_version: str | None = None
    source_file_sha256: str | None = None
    transformation_id: str | None = None
    license_id: str | None = None
    record_status: str | None = None
