"""Caso de uso derivado: fases ENSO (El Niño / La Niña / neutral) a partir del ONI publicado por NOAA.

Regla (configurable en pipeline.toml): un episodio existe cuando el ONI se mantiene en o más allá de ±umbral durante al
menos N trimestres móviles consecutivos (NOAA usa 0.5 °C y 5). Una racha aún abierta al final de la serie que no llega
a N se marca provisional. La intensidad usa cortes de convención común (0.5 / 1.0 / 1.5 / 2.0 °C), no una clasificación
oficial de NOAA. Todo el resultado es `derived`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from itertools import groupby
from typing import Any

from hazardcommons_core.application.lineage import LineageRecorder, silver_path, summarize
from hazardcommons_core.application.process import NothingToProcessError, ValidationFailedError
from hazardcommons_core.domain.contracts import ENSO_PHASES, SERIES_OBSERVATIONS
from hazardcommons_core.domain.values import ValueStatus
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.connector import RunContext
from hazardcommons_core.ports.storage import TableRef, TableStore
from hazardcommons_core.ports.validation import Validator

NOAA_THRESHOLD_DEGC = 0.5
NOAA_MINIMUM_CONSECUTIVE_SEASONS = 5
STRENGTH_CUTS = ((2.0, "very_strong"), (1.5, "strong"), (1.0, "moderate"), (0.5, "weak"))
PHASE_BY_SIGN = {1: "el_nino", -1: "la_nina", 0: "neutral"}


@dataclass(frozen=True, slots=True)
class OniSeason:
    season_id: str
    period_start: date
    period_end: date
    anomaly: float


@dataclass(frozen=True, slots=True)
class EnsoRule:
    threshold: float = NOAA_THRESHOLD_DEGC
    minimum_consecutive_seasons: int = NOAA_MINIMUM_CONSECUTIVE_SEASONS

    @classmethod
    def from_settings(cls, settings: Mapping[str, Any]) -> EnsoRule:
        return cls(
            float(settings.get("threshold", NOAA_THRESHOLD_DEGC)),
            int(settings.get("minimum_consecutive_seasons", NOAA_MINIMUM_CONSECUTIVE_SEASONS)),
        )

    def sign(self, anomaly: float) -> int:
        if anomaly >= self.threshold:
            return 1
        if anomaly <= -self.threshold:
            return -1
        return 0

    @property
    def description(self) -> str:
        return (
            f"ONI >= +{self.threshold} (El Niño) o <= -{self.threshold} (La Niña) durante al menos "
            f"{self.minimum_consecutive_seasons} trimestres consecutivos; intensidad por cortes 0.5/1.0/1.5/2.0 °C "
            "(convención común, no oficial de NOAA)."
        )


def _strength(anomaly: float) -> str | None:
    return next((label for cut, label in STRENGTH_CUTS if abs(anomaly) >= cut), None)


def classify_enso(seasons: Sequence[OniSeason], rule: EnsoRule) -> list[dict[str, Any]]:
    ordered = sorted(seasons, key=lambda season: season.period_start)
    classified: list[dict[str, Any]] = []
    position = 0
    for sign, run in groupby(ordered, key=lambda season: rule.sign(season.anomaly)):
        run_seasons = list(run)
        position += len(run_seasons)
        reaches_series_end = position == len(ordered)
        is_episode = sign != 0 and len(run_seasons) >= rule.minimum_consecutive_seasons
        is_provisional = sign != 0 and not is_episode and reaches_series_end
        phase = PHASE_BY_SIGN[sign] if is_episode or is_provisional else "neutral"
        classified += [
            {
                "season_id": season.season_id,
                "period_start": season.period_start,
                "period_end": season.period_end,
                "oni_anomaly": season.anomaly,
                "phase": phase,
                "is_provisional": str(is_provisional).lower(),
                "strength": None if phase == "neutral" else _strength(season.anomaly),
                "consecutive_seasons": len(run_seasons) if phase != "neutral" else 0,
                "method": rule.description,
                "value_status": str(ValueStatus.DERIVED),
            }
            for season in run_seasons
        ]
    return classified


@dataclass(frozen=True, slots=True)
class EnsoResult:
    seasons: int
    latest: Mapping[str, Any]
    table: TableRef


class ClassifyEnsoPhases:
    def __init__(self, registry: Registry, run: RunContext, settings: Mapping[str, Any]) -> None:
        self._registry = registry
        self._run = run
        self._series_id = str(settings.get("series_id", "noaa-cpc-oni"))
        self._rule = EnsoRule.from_settings(settings)

    def run(self) -> EnsoResult:
        tables = self._registry.resolve(TableStore)
        parts = tables.list(silver_path(SERIES_OBSERVATIONS))
        seasons = [
            OniSeason(row["source_record_id"], row["period_start"], row["period_end"], row["value"])
            for part in parts
            for row in tables.read(part)
            if row["series_id"] == self._series_id and row["value"] is not None
        ]
        if not seasons:
            raise NothingToProcessError(
                f"No hay observaciones de '{self._series_id}'. Ingiere y procesa el ONI primero."
            )

        lineage = LineageRecorder(self._registry, self._run)
        parameters = {"series_id": self._series_id, "threshold": self._rule.threshold,
                      "minimum_consecutive_seasons": self._rule.minimum_consecutive_seasons}  # fmt: skip
        pending = lineage.start("classify_enso_phases", parameters, [part.sha256 for part in parts])
        rows = [{**row, "transformation_id": pending.transformation_id} for row in classify_enso(seasons, self._rule)]

        report = self._registry.resolve(Validator).validate(ENSO_PHASES, rows)
        if not report.passed:
            raise ValidationFailedError(report)
        table = tables.write(silver_path(ENSO_PHASES), rows)
        lineage.finish(pending, [table.sha256], summarize(report))
        return EnsoResult(len(rows), rows[-1], table)
