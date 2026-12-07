"""Eventos físicos (separados de los impactos humanos)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any

from hazardcommons_core.domain.values import Measured


class IdentityStatus(StrEnum):
    SINGLE_SOURCE = "single_source"
    CONFIRMED = "confirmed"
    PROBABLE = "probable"
    UNRESOLVED = "unresolved"


@dataclass(frozen=True, slots=True)
class PhysicalEvent:
    """Representación canónica de un evento físico.

    No se fuerza una métrica universal: magnitud, lluvia o caudal no son
    intercambiables, por eso ``primary_metric`` lleva su unidad.
    """

    event_id: str
    hazard_taxonomy_code: str
    hazard_type: str
    event_start_utc: datetime
    identity_status: IdentityStatus = IdentityStatus.SINGLE_SOURCE
    event_end_utc: datetime | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    geometry_wkb: bytes | None = None
    location_precision: str | None = None
    country_iso3: str | None = None
    admin_level_1_code: str | None = None
    admin_level_2_code: str | None = None
    primary_metric: Measured[Decimal] = field(default_factory=Measured.unknown)
    source_specific_attributes: Mapping[str, Any] = field(default_factory=dict)
