"""Registros de impacto atribuidos a una fuente."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any

from hazardcommons_core.domain.values import Measured


def _unknown() -> Measured[Any]:
    return Measured.unknown()


@dataclass(frozen=True, slots=True)
class ImpactRecord:
    """Observación de impacto para un ámbito geográfico y temporal definido.

    Cada medida empieza como ``unknown``. No se infieren personas a partir de
    familias ni al revés.
    """

    impact_id: str
    source_record_key: str
    country_iso3: str
    geographic_scope_type: str
    observation_period_start: date | None = None
    observation_period_end: date | None = None
    # Queda en None hasta que exista una asociación documentada.
    event_id: str | None = None
    admin_level_1_code: str | None = None
    admin_level_2_code: str | None = None
    admin_level_3_code: str | None = None
    deaths_total: Measured[int] = field(default_factory=_unknown)
    missing_total: Measured[int] = field(default_factory=_unknown)
    injured_total: Measured[int] = field(default_factory=_unknown)
    affected_people: Measured[int] = field(default_factory=_unknown)
    displaced_people: Measured[int] = field(default_factory=_unknown)
    affected_families: Measured[int] = field(default_factory=_unknown)
    displaced_families: Measured[int] = field(default_factory=_unknown)
    houses_destroyed: Measured[int] = field(default_factory=_unknown)
    houses_damaged: Measured[int] = field(default_factory=_unknown)
    economic_loss: Measured[Decimal] = field(default_factory=_unknown)
    economic_loss_currency: str | None = None
    economic_loss_price_year: int | None = None
    # Solo si la fuente la reporta.
    demographic_breakdown: Mapping[str, Any] | None = None
    qualification_as_reported: str | None = None
