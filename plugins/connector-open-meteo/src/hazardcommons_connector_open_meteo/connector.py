"""Conector de series diarias de Open-Meteo para lugares configurados.

Open-Meteo es una capa de acceso a modelos (reanálisis para lluvia, GloFAS para caudal): sus valores se guardan como
`estimated_by_source`, no como observaciones de estación. El lugar de cada artefacto se recupera de la URL exacta de la
consulta, y los días sin valor publicado quedan `unknown`, nunca 0.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, timedelta
from decimal import Decimal
from typing import Any
from urllib.parse import parse_qs, urlsplit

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

DEFAULT_LOOKBACK = timedelta(days=30)
BATCH_SIZE = 50


@dataclass(frozen=True, slots=True)
class Location:
    location_id: str
    name: str
    latitude: str
    longitude: str

    @classmethod
    def from_settings(cls, raw: Mapping[str, Any]) -> Location:
        return cls(str(raw["id"]), str(raw.get("name", raw["id"])), str(raw["latitude"]), str(raw["longitude"]))


def _query_coordinates(url: str) -> tuple[tuple[str, str], ...]:
    query = parse_qs(urlsplit(url).query)
    try:
        latitudes = query["latitude"][0].split(",")
        longitudes = query["longitude"][0].split(",")
    except (IndexError, KeyError) as error:
        raise SourceSchemaError(f"La URL del artefacto no contiene latitude/longitude: {url}") from error
    if not latitudes or len(latitudes) != len(longitudes) or any(not item for item in (*latitudes, *longitudes)):
        raise SourceSchemaError(f"La URL del artefacto tiene coordenadas incompletas: {url}")
    return tuple(zip(latitudes, longitudes, strict=True))


class OpenMeteoDailyConnector:
    def __init__(self, source: Source, variable: str, locations: Sequence[Location]) -> None:
        if not source.access_url:
            raise SourceSchemaError(f"La fuente '{source.source_id}' no tiene access_url configurada.")
        if not locations:
            raise SourceSchemaError(f"La fuente '{source.source_id}' no tiene lugares configurados.")
        self._source = source
        self._variable = variable
        self._location_by_coordinates = {(location.latitude, location.longitude): location for location in locations}
        if len(self._location_by_coordinates) != len(locations):
            raise SourceSchemaError(f"La fuente '{source.source_id}' tiene coordenadas de lugar duplicadas.")

    @property
    def source(self) -> Source:
        return self._source

    def fetch(self, request: FetchRequest, http: HttpClient, clock: Clock) -> Iterator[SourceArtifact]:
        end_day = (request.end or clock.now()).astimezone(UTC).date()
        start_day = (request.start or (request.end or clock.now()) - DEFAULT_LOOKBACK).astimezone(UTC).date()
        locations = tuple(self._location_by_coordinates.values())
        for offset in range(0, len(locations), BATCH_SIZE):
            batch = locations[offset : offset + BATCH_SIZE]
            query_params = {
                "latitude": ",".join(location.latitude for location in batch),
                "longitude": ",".join(location.longitude for location in batch),
                "daily": self._variable,
                "start_date": start_day.isoformat(),
                "end_date": end_day.isoformat(),
                "timezone": "UTC",
                **request.params,
            }
            response = http.get(self._source.access_url or "", params=query_params)
            yield SourceArtifact.from_bytes(
                source_id=self._source.source_id,
                url=response.url,
                retrieved_at=clock.now(),
                content=response.content,
                media_type=response.media_type,
                http_status=response.status,
                request_params=query_params,
            )

    def parse(self, artifact: SourceArtifact, run: RunContext) -> Iterator[SourceRecord]:
        locations = self._locations_for(artifact.url)
        documents = self._documents(artifact.content, len(locations))
        for location, document in zip(locations, documents, strict=True):
            daily = document["daily"]
            days, values = daily["time"], daily[self._variable]
            if not isinstance(days, list) or not isinstance(values, list) or len(days) != len(values):
                raise SourceSchemaError(
                    f"Fechas y valores de {self._variable} no coinciden para {location.location_id}."
                )
            unit = document.get("daily_units", {}).get(self._variable)
            for day, value in zip(days, values, strict=True):
                record_id = f"{location.location_id}:{day}"
                yield SourceRecord(
                    source_record_key=f"{self._source.source_id}:{record_id}",
                    source_id=self._source.source_id,
                    source_record_id=record_id,
                    payload={
                        "date": day,
                        "value": value,
                        "unit": unit,
                        "location_id": location.location_id,
                        "location_name": location.name,
                        "latitude": location.latitude,
                        "longitude": location.longitude,
                        "grid_latitude": document.get("latitude"),
                        "grid_longitude": document.get("longitude"),
                        "elevation_m": document.get("elevation"),
                    },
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
        day = date.fromisoformat(payload["date"])
        value = payload["value"]
        yield SeriesObservation(
            series_id=f"{self._source.source_id}:{payload['location_id']}",
            variable=self._variable,
            period_start=day,
            period_end=day,
            measurement=(
                Measured.unknown()
                if value is None
                else Measured(Decimal(str(value)), ValueStatus.ESTIMATED_BY_SOURCE, payload["unit"])
            ),
            location_id=payload["location_id"],
            latitude=Decimal(payload["latitude"]),
            longitude=Decimal(payload["longitude"]),
            attributes={
                "location_name": payload["location_name"],
                "grid_latitude": payload["grid_latitude"],
                "grid_longitude": payload["grid_longitude"],
                "elevation_m": payload["elevation_m"],
                "model_based": True,
            },
        )

    def _locations_for(self, url: str) -> tuple[Location, ...]:
        coordinates = _query_coordinates(url)
        try:
            return tuple(self._location_by_coordinates[item] for item in coordinates)
        except KeyError as error:
            raise SourceSchemaError(
                f"Coordenadas {error.args[0]} no corresponden a ningún lugar configurado."
            ) from error

    def _documents(self, content: bytes, expected_count: int) -> tuple[Mapping[str, Any], ...]:
        try:
            response = json.loads(content)
        except json.JSONDecodeError as error:
            raise SourceSchemaError(f"Respuesta Open-Meteo no es JSON válido: {error}") from error
        if isinstance(response, dict) and expected_count == 1:
            response = [response]
        if not isinstance(response, list) or len(response) != expected_count:
            raise SourceSchemaError(
                f"Open-Meteo devolvió {len(response) if isinstance(response, list) else 'una respuesta no-lista'} "
                f"para {expected_count} ubicaciones."
            )
        documents = []
        for document in response:
            daily = document.get("daily") if isinstance(document, dict) else None
            if not isinstance(daily, dict) or "time" not in daily or self._variable not in daily:
                raise SourceSchemaError(
                    f"Respuesta Open-Meteo sin daily.time/daily.{self._variable} (¿cambió el esquema?)."
                )
            documents.append(document)
        return tuple(documents)
