"""Valores con estado explícito: cero y desconocido son estados distintos."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from enum import StrEnum


class ValueStatus(StrEnum):
    """Naturaleza de un valor. Ver docs/datos/procedencia.md."""

    OBSERVED = "observed"
    REPORTED = "reported"
    ESTIMATED_BY_SOURCE = "estimated_by_source"
    DERIVED = "derived"
    UNKNOWN = "unknown"
    NOT_APPLICABLE = "not_applicable"


_EMPTY_STATUSES = frozenset({ValueStatus.UNKNOWN, ValueStatus.NOT_APPLICABLE})


@dataclass(frozen=True, slots=True)
class Measured[T]:
    """Un valor junto a su estado y unidad.

    Invariantes:
    - Un valor ausente solo puede ser ``unknown`` o ``not_applicable``.
    - Un valor presente (incluido ``0``) nunca puede ser ``unknown``.
    """

    value: T | None
    status: ValueStatus
    unit: str | None = None

    def __post_init__(self) -> None:
        if self.value is None and self.status not in _EMPTY_STATUSES:
            raise ValueError(f"Un valor nulo no puede tener estado '{self.status}'")
        if self.value is not None and self.status in _EMPTY_STATUSES:
            raise ValueError(f"Un valor presente no puede tener estado '{self.status}'")

    @classmethod
    def unknown(cls) -> Measured[T]:
        return cls(None, ValueStatus.UNKNOWN)

    @property
    def is_known(self) -> bool:
        return self.value is not None


def sha256_hex(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()
