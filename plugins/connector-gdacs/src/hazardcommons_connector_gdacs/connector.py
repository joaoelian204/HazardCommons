"""Conector de la lista de eventos de GDACS (GeoJSON) para un país: inundaciones, sequías, sismos, volcanes, ciclones e incendios.

GDACS publica alertas sobre eventos de gran escala. La severidad y el nivel de alerta son estimaciones de GDACS sobre el
impacto potencial, no mediciones de daño, y se conservan como atributos. HTTP 204 (sin eventos) se trata como lista vacía.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Mapping
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

from hazardcommons_core.domain import (
    Measured,
    NormalizedEntity,
    PhysicalEvent,
    Provenance,
    Source,
    SourceArtifact,
    SourceRecord,
    ValueStatus,
)
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, RunContext, SourceSchemaError

DEFAULT_LOOKBACK = timedelta(days=365)
TAXONOMY_BY_EVENT_TYPE = {
    "EQ": "geo.earthquake",
    "FL": "hydro.flood",
    "DR": "climate.drought",
    "VO": "geo.volcano",
    "TC": "meteo.tropical_cyclone",
    "WF": "climate.wildfire",
}
UNMAPPED_TAXONOMY = "unmapped"
PRESERVED_PROPERTIES = (
    "eventtype", "eventid", "episodeid", "name", "country", "iso3", "alertlevel", "alertscore",
    "episodealertlevel", "glide", "iscurrent", "istemporary", "source", "datemodified",
)  # fmt: skip


def _features(content: bytes) -> list[Mapping[str, Any]]:
    if not content.strip():
        return []
    try:
        document = json.loads(content)
    except json.JSONDecodeError as error:
        raise SourceSchemaError(f"Respuesta GDACS no es JSON válido: {error}") from error
    features = document.get("features") if isinstance(document, dict) else None
    if not isinstance(features, list):
        raise SourceSchemaError("Respuesta GDACS sin lista 'features' (¿cambió el esquema?).")
    return features


def _utc(text: str | None) -> datetime | None:
    if not text:
        return None
    moment = datetime.fromisoformat(text)
    return moment.replace(tzinfo=UTC) if moment.tzinfo is None else moment.astimezone(UTC)


class GdacsEventsConnector:
    def __init__(self, source: Source, country: str) -> None:
        if not source.access_url:
            raise SourceSchemaError(f"La fuente '{source.source_id}' no tiene access_url configurada.")
        self._source = source
        self._country = country

    @property
    def source(self) -> Source:
        return self._source

    def fetch(self, request: FetchRequest, http: HttpClient, clock: Clock) -> Iterator[SourceArtifact]:
        end = request.end or clock.now()
        start = request.start or end - DEFAULT_LOOKBACK
        query_params = {
            "country": self._country,
            "fromdate": start.date().isoformat(),
            "todate": end.date().isoformat(),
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
        for feature in _features(artifact.content):
            properties = feature.get("properties") or {}
            record_id = f"{properties.get('eventtype')}:{properties.get('eventid')}"
            report_url = (properties.get("url") or {}).get("report")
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
                    source_record_url=report_url,
                    source_dataset=self._source.dataset_name,
                    source_published_at=_utc(properties.get("datemodified")),
                    source_file_sha256=artifact.sha256,
                    license_id=self._source.license_id,
                ),
            )

    def normalize(self, record: SourceRecord) -> Iterator[NormalizedEntity]:
        properties = record.payload.get("properties") or {}
        start = _utc(properties.get("fromdate"))
        if start is None:
            raise SourceSchemaError(f"El evento GDACS '{record.source_record_id}' no tiene 'fromdate'.")
        longitude, latitude = ((record.payload.get("geometry") or {}).get("coordinates") or [None, None])[:2]
        severity = properties.get("severitydata") or {}
        event_type = str(properties.get("eventtype"))
        yield PhysicalEvent(
            event_id=f"gdacs:{record.source_record_id}",
            hazard_taxonomy_code=TAXONOMY_BY_EVENT_TYPE.get(event_type, UNMAPPED_TAXONOMY),
            hazard_type=event_type,
            event_start_utc=start,
            event_end_utc=_utc(properties.get("todate")),
            latitude=None if latitude is None else Decimal(str(latitude)),
            longitude=None if longitude is None else Decimal(str(longitude)),
            country_iso3=properties.get("iso3") or None,
            primary_metric=(
                Measured.unknown()
                if severity.get("severity") is None
                else Measured(
                    Decimal(str(severity["severity"])), ValueStatus.REPORTED, severity.get("severityunit") or None
                )
            ),
            source_specific_attributes={
                "severity_text": severity.get("severitytext"),
                **{key: properties[key] for key in PRESERVED_PROPERTIES if key in properties},
            },
        )
