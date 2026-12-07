"""Transformaciones reproducibles y manifiestos de publicación."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class Transformation:
    transformation_id: str
    pipeline_version: str
    schema_version: str
    operation_name: str
    executed_at: datetime
    operation_parameters: Mapping[str, Any] = field(default_factory=dict)
    input_fingerprints: tuple[str, ...] = ()
    output_fingerprints: tuple[str, ...] = ()
    validation_summary: str | None = None


@dataclass(frozen=True, slots=True)
class DatasetEntry:
    dataset_id: str
    path: str
    format: str
    sha256: str
    source_ids: tuple[str, ...]
    # Se calcula al construir. Nunca se publica un conteo inventado.
    row_count: int | None = None
    compression: str | None = None
    license_notes: str | None = None


@dataclass(frozen=True, slots=True)
class ReleaseManifest:
    release: str
    created_at: datetime
    pipeline_version: str
    schema_version: str
    datasets: tuple[DatasetEntry, ...]
    project: str = "HazardCommons"
