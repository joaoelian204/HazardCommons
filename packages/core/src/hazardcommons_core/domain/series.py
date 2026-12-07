"""Observaciones de series temporales (índices climáticos, lluvia, caudal): un valor por periodo, separado de los eventos."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any

from hazardcommons_core.domain.documents import SituationReport
from hazardcommons_core.domain.events import PhysicalEvent
from hazardcommons_core.domain.impacts import ImpactRecord
from hazardcommons_core.domain.territory import TerritorialUnit
from hazardcommons_core.domain.values import Measured


@dataclass(frozen=True, slots=True)
class SeriesObservation:
    series_id: str
    variable: str
    period_start: date
    period_end: date
    measurement: Measured[Decimal]
    location_id: str | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    attributes: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.period_end < self.period_start:
            raise ValueError(f"Periodo inválido en '{self.series_id}': termina antes de empezar.")

    @property
    def observation_id(self) -> str:
        return f"{self.series_id}|{self.period_start.isoformat()}"


type NormalizedEntity = PhysicalEvent | ImpactRecord | SeriesObservation | SituationReport | TerritorialUnit
