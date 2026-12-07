"""Caso de uso: puntos de referencia de unidades territoriales para alimentar series por lugar (p. ej. lluvia por cantón)."""

from __future__ import annotations

from dataclasses import dataclass

from hazardcommons_core.application.lineage import silver_path
from hazardcommons_core.application.process import NothingToProcessError
from hazardcommons_core.domain.contracts import TERRITORIAL_UNITS
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.storage import TableStore


@dataclass(frozen=True, slots=True)
class ReferencePoint:
    location_id: str
    name: str
    latitude: float
    longitude: float
    parent_name: str | None


class ExportReferencePoints:
    def __init__(self, registry: Registry) -> None:
        self._registry = registry

    def run(self, level: str) -> list[ReferencePoint]:
        tables = self._registry.resolve(TableStore)
        points = [
            ReferencePoint(
                location_id=f"{row['level']}-{row['code']}",
                name=f"{row['name'].title()} ({(row['parent_name'] or '').title()})",
                latitude=row["reference_latitude"],
                longitude=row["reference_longitude"],
                parent_name=row["parent_name"],
            )
            for part in tables.list(silver_path(TERRITORIAL_UNITS))
            for row in tables.read(part)
            if row["level"] == level
        ]
        if not points:
            raise NothingToProcessError(
                f"No hay unidades de nivel '{level}'. Ingiere y procesa la cartografía primero."
            )
        return sorted(points, key=lambda point: point.location_id)
