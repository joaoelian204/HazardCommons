"""Conector del Oceanic Niño Index (ONI) de NOAA CPC: tabla de texto `SEAS YR TOTAL ANOM` con trimestres móviles.

Convención de NOAA para el año: `DJF 1950` abarca dic-1949 a feb-1950; el resto de trimestres empiezan en el año indicado
(`NDJ 1950` = nov-1950 a ene-1951). La anomalía se guarda como valor `reported` por la fuente; la clasificación en fases
El Niño / La Niña es un cálculo aparte (derivado).
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from hazardcommons_core.domain import (
    Measured,
    NormalizedEntity,
    Provenance,
    SeriesObservation,
    Source,
    SourceArtifact,
    SourceRecord,
    ValueStatus,
)
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, RunContext, SourceSchemaError

SERIES_ID = "noaa-cpc-oni"
VARIABLE = "oni_anomaly"
UNIT = "degC"
EXPECTED_HEADER = ("SEAS", "YR", "TOTAL", "ANOM")
SEASON_START_MONTH = {
    "DJF": 12, "JFM": 1, "FMA": 2, "MAM": 3, "AMJ": 4, "MJJ": 5,
    "JJA": 6, "JAS": 7, "ASO": 8, "SON": 9, "OND": 10, "NDJ": 11,
}  # fmt: skip
MONTHS_PER_SEASON = 3


def _add_months(first_day: date, months: int) -> date:
    month_index = first_day.month - 1 + months
    return date(first_day.year + month_index // 12, month_index % 12 + 1, 1)


def season_period(season: str, year: int) -> tuple[date, date]:
    start_month = SEASON_START_MONTH[season]
    start = date(year - 1 if season == "DJF" else year, start_month, 1)
    return start, _add_months(start, MONTHS_PER_SEASON) - timedelta(days=1)


def _oni_rows(content: bytes) -> list[tuple[str, int, Decimal, Decimal]]:
    header, *lines = content.decode("utf-8").strip().splitlines()
    if tuple(header.split()) != EXPECTED_HEADER:
        raise SourceSchemaError(f"Cabecera ONI inesperada: {header!r} (¿cambió el formato de NOAA?).")
    rows = []
    for line in lines:
        season, year, total, anomaly = line.split()
        if season not in SEASON_START_MONTH:
            raise SourceSchemaError(f"Trimestre ONI desconocido: {season!r}")
        try:
            rows.append((season, int(year), Decimal(total), Decimal(anomaly)))
        except (ValueError, InvalidOperation) as error:
            raise SourceSchemaError(f"Fila ONI inválida: {line!r}") from error
    return rows


class NoaaOniConnector:
    def __init__(self, source: Source) -> None:
        if not source.access_url:
            raise SourceSchemaError(f"La fuente '{source.source_id}' no tiene access_url configurada.")
        self._source = source

    @property
    def source(self) -> Source:
        return self._source

    def fetch(self, request: FetchRequest, http: HttpClient, clock: Clock) -> Iterator[SourceArtifact]:
        response = http.get(self._source.access_url or "")
        yield SourceArtifact.from_bytes(
            source_id=self._source.source_id,
            url=response.url,
            retrieved_at=clock.now(),
            content=response.content,
            media_type=response.media_type,
            http_status=response.status,
        )

    def parse(self, artifact: SourceArtifact, run: RunContext) -> Iterator[SourceRecord]:
        for season, year, total, anomaly in _oni_rows(artifact.content):
            record_id = f"{season} {year}"
            yield SourceRecord(
                source_record_key=f"{self._source.source_id}:{record_id}",
                source_id=self._source.source_id,
                source_record_id=record_id,
                payload={"season": season, "year": year, "total_degC": str(total), "anomaly_degC": str(anomaly)},
                provenance=Provenance(
                    source_id=self._source.source_id,
                    source_record_id=record_id,
                    retrieved_at=artifact.retrieved_at,
                    pipeline_version=run.pipeline_version,
                    schema_version=run.schema_version,
                    source_record_url=artifact.url,
                    source_dataset=self._source.dataset_name,
                    source_file_sha256=artifact.sha256,
                    license_id=self._source.license_id,
                ),
            )

    def normalize(self, record: SourceRecord) -> Iterator[NormalizedEntity]:
        payload = record.payload
        period_start, period_end = season_period(payload["season"], payload["year"])
        yield SeriesObservation(
            series_id=SERIES_ID,
            variable=VARIABLE,
            period_start=period_start,
            period_end=period_end,
            measurement=Measured(Decimal(payload["anomaly_degC"]), ValueStatus.REPORTED, UNIT),
            attributes={"season": payload["season"], "total_degC": float(payload["total_degC"])},
        )
