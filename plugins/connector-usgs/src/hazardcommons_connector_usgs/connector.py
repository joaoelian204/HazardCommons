"""Conector del catálogo FDSN de USGS (GeoJSON): ventanas de tiempo que se parten a la mitad si alcanzan el límite de resultados."""

from __future__ import annotations

import json
from collections.abc import Iterator, Mapping
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

from hazardcommons_core.domain import (
    ImpactRecord,
    Measured,
    PhysicalEvent,
    Provenance,
    Source,
    SourceArtifact,
    SourceRecord,
    ValueStatus,
)
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, RunContext, SourceSchemaError

SOURCE_ID = "usgs-earthquakes"
DEFAULT_LOOKBACK = timedelta(days=1)
DEFAULT_WINDOW = timedelta(days=7)
MINIMUM_WINDOW = timedelta(hours=1)
MAX_RESULTS_PER_QUERY = 20_000
TAXONOMY_BY_USGS_TYPE = {"earthquake": "geo.earthquake"}
UNMAPPED_TAXONOMY = "unmapped"
PRESERVED_PROPERTIES = ("magType", "place", "status", "net", "code", "title", "tsunami", "sig", "alert")


def _utc_from_epoch_millis(epoch_millis: int | None) -> datetime | None:
    return None if epoch_millis is None else datetime.fromtimestamp(epoch_millis / 1000, tz=UTC)


def _decimal_or_none(value: float | int | None) -> Decimal | None:
    return None if value is None else Decimal(str(value))


def _features(content: bytes) -> list[Mapping[str, Any]]:
    try:
        document = json.loads(content)
    except json.JSONDecodeError as error:
        raise SourceSchemaError(f"Respuesta USGS no es JSON válido: {error}") from error
    features = document.get("features") if isinstance(document, dict) else None
    if not isinstance(features, list):
        raise SourceSchemaError("Respuesta USGS sin lista 'features' (¿cambió el esquema?).")
    return features


class UsgsEarthquakeConnector:
    def __init__(self, source: Source, window: timedelta = DEFAULT_WINDOW) -> None:
        if not source.access_url:
            raise SourceSchemaError(f"La fuente '{source.source_id}' no tiene access_url configurada.")
        self._source = source
        self._window = window

    @property
    def source(self) -> Source:
        return self._source

    def fetch(self, request: FetchRequest, http: HttpClient, clock: Clock) -> Iterator[SourceArtifact]:
        end = request.end or clock.now()
        start = request.start or end - DEFAULT_LOOKBACK
        window_start = start
        while window_start < end:
            window_end = min(window_start + self._window, end)
            yield from self._fetch_window(window_start, window_end, request.params, http, clock)
            window_start = window_end

    def parse(self, artifact: SourceArtifact, run: RunContext) -> Iterator[SourceRecord]:
        for feature in _features(artifact.content):
            record_id = str(feature["id"])
            properties = feature.get("properties") or {}
            yield SourceRecord(
                source_record_key=f"{self._source.source_id}:{record_id}",
                source_id=self._source.source_id,
                source_record_id=record_id,
                payload=feature,
                provenance=Provenance(
                    source_id=self._source.source_id,
                    source_record_id=record_id,
                    retrieved_at=artifact.retrieved_at,
                    pipeline_version=run.pipeline_version,
                    schema_version=run.schema_version,
                    source_record_url=properties.get("url"),
                    source_dataset=self._source.dataset_name,
                    source_published_at=_utc_from_epoch_millis(properties.get("updated")),
                    source_file_sha256=artifact.sha256,
                    license_id=self._source.license_id,
                ),
            )

    def normalize(self, record: SourceRecord) -> Iterator[PhysicalEvent | ImpactRecord]:
        properties = record.payload.get("properties") or {}
        longitude, latitude, depth_km = self._coordinates(record.payload)
        event_time = _utc_from_epoch_millis(properties.get("time"))
        if event_time is None:
            raise SourceSchemaError(f"El registro USGS '{record.source_record_id}' no tiene 'time'.")

        usgs_type = str(properties.get("type") or "unknown")
        magnitude = properties.get("mag")
        yield PhysicalEvent(
            event_id=f"usgs:{record.source_record_id}",
            hazard_taxonomy_code=TAXONOMY_BY_USGS_TYPE.get(usgs_type, UNMAPPED_TAXONOMY),
            hazard_type=usgs_type,
            event_start_utc=event_time,
            latitude=_decimal_or_none(latitude),
            longitude=_decimal_or_none(longitude),
            primary_metric=(
                Measured.unknown()
                if magnitude is None
                else Measured(Decimal(str(magnitude)), ValueStatus.OBSERVED, properties.get("magType"))
            ),
            source_specific_attributes={
                "depth_km": depth_km,
                **{key: properties[key] for key in PRESERVED_PROPERTIES if key in properties},
            },
        )

    def _fetch_window(
        self,
        window_start: datetime,
        window_end: datetime,
        extra_params: Mapping[str, str],
        http: HttpClient,
        clock: Clock,
    ) -> Iterator[SourceArtifact]:
        query_params = {
            "format": "geojson",
            "orderby": "time-asc",
            "starttime": window_start.isoformat(),
            "endtime": window_end.isoformat(),
            "limit": str(MAX_RESULTS_PER_QUERY),
            **extra_params,
        }
        response = http.get(self._source.access_url or "", params=query_params)
        reached_result_limit = len(_features(response.content)) >= MAX_RESULTS_PER_QUERY
        window_is_splittable = window_end - window_start > MINIMUM_WINDOW
        if reached_result_limit and window_is_splittable:
            midpoint = window_start + (window_end - window_start) / 2
            yield from self._fetch_window(window_start, midpoint, extra_params, http, clock)
            yield from self._fetch_window(midpoint, window_end, extra_params, http, clock)
            return

        yield SourceArtifact.from_bytes(
            source_id=self._source.source_id,
            url=response.url,
            retrieved_at=clock.now(),
            content=response.content,
            media_type=response.media_type,
            http_status=response.status,
            request_params=query_params,
        )

    @staticmethod
    def _coordinates(feature: Mapping[str, Any]) -> tuple[float | None, float | None, float | None]:
        coordinates = list((feature.get("geometry") or {}).get("coordinates") or [])
        padded = [*coordinates, None, None, None][:3]
        return padded[0], padded[1], padded[2]
