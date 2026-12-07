"""Unidades territoriales de referencia (p. ej. cantones con su código DPA oficial) y su punto representativo."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class TerritorialUnit:
    unit_id: str
    code: str
    name: str
    level: str
    reference_latitude: Decimal
    reference_longitude: Decimal
    reference_point_method: str
    parent_code: str | None = None
    parent_name: str | None = None
    boundary_version: str | None = None
    area_km2: float | None = None
