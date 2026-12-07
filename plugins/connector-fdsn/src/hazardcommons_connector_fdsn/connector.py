"""Conector FDSN event en formato texto (`#EventID|Time|Latitude|...`), válido para cualquier agencia que implemente el estándar.

El formato texto no publica el tipo de evento: se asume sismo por tratarse de un catálogo sísmico y se deja constancia
en `event_type_assumed`. Un HTTP 204 (sin resultados) se procesa como ventana vacía.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Iterator, Mapping
from datetime import UTC, datetime, timedelta
from decimal import Decimal, InvalidOperation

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

REQUIRED_COLUMNS = frozenset({"EventID", "Time", "Latitude", "Longitude", "Magnitude", "MagType"})
PRESERVED_COLUMNS = ("Author", "Catalog", "Contributor", "ContributorID", "MagAuthor", "EventLocationName")
ASSUMED_HAZARD_TYPE = "earthquake"
EARTHQUAKE_TAXONOMY = "geo.earthquake"
DEFAULT_LOOKBACK = timedelta(days=1)
MINIMUM_WINDOW = timedelta(hours=1)


def _rows(content: bytes) -> list[dict[str, str]]:
    text = content.decode("utf-8").strip()
    if not text:
        return []
    header, *data_lines = text.splitlines()
    if not header.startswith("#"):
        raise SourceSchemaError("Respuesta FDSN sin cabecera '#EventID|...' (¿formato distinto a text?).")
    columns = [column.strip() for column in header.lstrip("#").split("|")]
    missing = REQUIRED_COLUMNS - set(columns)
    if missing:
        raise SourceSchemaError(f"Respuesta FDSN sin columnas requeridas: {sorted(missing)}")
    reader = csv.reader(io.StringIO("\n".join(data_lines)), delimiter="|")
    return [dict(zip(columns, (value.strip() for value in values), strict=False)) for values in reader if values]


def _decimal_or_none(text: str | None) -> Decimal | None:
    try:
        return Decimal(text) if text else None
    except InvalidOperation as error:
        raise SourceSchemaError(f"Valor numérico inválido en FDSN: {text!r}") from error


def _utc(text: str) -> datetime:
    moment = datetime.fromisoformat(text)
    return moment.replace(tzinfo=UTC) if moment.tzinfo is None else moment.astimezone(UTC)


class FdsnTextConnector:
    def __init__(self, source: Source, window: timedelta, max_results: int) -> None:
        if not source.access_url:
            raise SourceSchemaError(f"La fuente '{source.source_id}' no tiene access_url configurada.")
        self._source = source
        self._window = window
        self._max_results = max_results

    @property
    def source(self) -> Source:
        return self._source

    def fetch(self, request: FetchRequest, http: HttpClient, clock: Clock) -> Iterator[SourceArtifact]:
        end = request.end or clock.now()
        window_start = request.start or end - DEFAULT_LOOKBACK
        while window_start < end:
            window_end = min(window_start + self._window, end)
            yield from self._fetch_window(window_start, window_end, request.params, http, clock)
            window_start = window_end

    def parse(self, artifact: SourceArtifact, run: RunContext) -> Iterator[SourceRecord]:
        for row in _rows(artifact.content):
            record_id = row["EventID"]
            yield SourceRecord(
                source_record_key=f"{self._source.source_id}:{record_id}",
                source_id=self._source.source_id,
                source_record_id=record_id,
                payload=row,
                provenance=Provenance(
                    source_id=self._source.source_id,
                    source_record_id=record_id,
                    retrieved_at=artifact.retrieved_at,
                    pipeline_version=run.pipeline_version,
                    schema_version=run.schema_version,
                    source_dataset=self._source.dataset_name,
                    source_file_sha256=artifact.sha256,
                    license_id=self._source.license_id,
                ),
            )

    def normalize(self, record: SourceRecord) -> Iterator[PhysicalEvent | ImpactRecord]:
        row = record.payload
        magnitude = _decimal_or_none(row.get("Magnitude"))
        yield PhysicalEvent(
            event_id=f"{self._source.source_id}:{record.source_record_id}",
            hazard_taxonomy_code=EARTHQUAKE_TAXONOMY,
            hazard_type=ASSUMED_HAZARD_TYPE,
            event_start_utc=_utc(row["Time"]),
            latitude=_decimal_or_none(row.get("Latitude")),
            longitude=_decimal_or_none(row.get("Longitude")),
            primary_metric=(
                Measured.unknown()
                if magnitude is None
                else Measured(magnitude, ValueStatus.OBSERVED, row.get("MagType") or None)
            ),
            source_specific_attributes={
                "depth_km": float(depth) if (depth := _decimal_or_none(row.get("Depth/km"))) is not None else None,
                "event_type_assumed": True,
                **{column: row[column] for column in PRESERVED_COLUMNS if row.get(column)},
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
            "format": "text",
            "orderby": "time-asc",
            "starttime": window_start.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S"),
            "endtime": window_end.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S"),
            "limit": str(self._max_results),
            **extra_params,
        }
        response = http.get(self._source.access_url or "", params=query_params)
        reached_result_limit = len(_rows(response.content)) >= self._max_results
        if reached_result_limit and window_end - window_start > MINIMUM_WINDOW:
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
