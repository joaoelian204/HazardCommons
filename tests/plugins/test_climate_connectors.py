"""Conectores de clima e hidrología (NOAA ONI, Open-Meteo, GDACS) con fixtures sintéticos, sin red."""

import json
from datetime import UTC, date, datetime
from decimal import Decimal
from urllib.parse import urlencode

import pytest

from hazardcommons_connector_gdacs import GdacsEventsConnector
from hazardcommons_connector_noaa_cpc import NoaaOniConnector, season_period
from hazardcommons_connector_open_meteo import Location, OpenMeteoDailyConnector
from hazardcommons_core.domain import PhysicalEvent, SeriesObservation, SourceArtifact, ValueStatus
from hazardcommons_core.ports import FetchRequest, HttpResponse, SourceSchemaError
from tests.conftest import FIXTURES, TEST_RUN, FixedClock, make_source

GUAYAQUIL = Location("guayaquil", "Guayaquil", "-2.1894", "-79.8891")
GUAYAQUIL_URL = "https://archive.test/v1/archive?latitude=-2.1894&longitude=-79.8891&daily=precipitation_sum"


def _artifact(source_id: str, content: bytes, url: str = "https://example.test") -> SourceArtifact:
    return SourceArtifact.from_bytes(source_id=source_id, url=url, retrieved_at=FixedClock().now(), content=content)


def _entities(connector, artifact: SourceArtifact) -> list:  # type: ignore[no-untyped-def]
    return [entity for record in connector.parse(artifact, TEST_RUN) for entity in connector.normalize(record)]


class OpenMeteoBatchHttp:
    def __init__(self) -> None:
        self.calls: list[dict[str, str]] = []

    def get(self, url: str, *, params: dict[str, str], headers: object = None) -> HttpResponse:
        self.calls.append(params)
        coordinates = zip(params["latitude"].split(","), params["longitude"].split(","), strict=True)
        document = [
            {
                "latitude": float(latitude),
                "longitude": float(longitude),
                "daily_units": {"precipitation_sum": "mm"},
                "daily": {"time": [params["start_date"]], "precipitation_sum": [0]},
            }
            for latitude, longitude in coordinates
        ]
        return HttpResponse(
            url=f"{url}?{urlencode(params)}",
            status=200,
            content=json.dumps(document).encode(),
            media_type="application/json",
        )


@pytest.mark.parametrize(
    ("season", "year", "expected"),
    [
        ("DJF", 2026, (date(2025, 12, 1), date(2026, 2, 28))),
        ("SON", 2026, (date(2026, 9, 1), date(2026, 11, 30))),
        ("NDJ", 2025, (date(2025, 11, 1), date(2026, 1, 31))),
    ],
)
def test_oni_seasons_follow_noaa_year_convention(season: str, year: int, expected: tuple[date, date]) -> None:
    assert season_period(season, year) == expected


def test_oni_anomalies_become_reported_series_observations() -> None:
    connector = NoaaOniConnector(make_source(source_id="noaa-cpc-oni"))
    observations = _entities(connector, _artifact("noaa-cpc-oni", (FIXTURES / "noaa" / "oni.txt").read_bytes()))
    assert len(observations) == 10
    last: SeriesObservation = observations[-1]
    assert (last.series_id, last.period_start, last.measurement.value) == (
        "noaa-cpc-oni",
        date(2026, 7, 1),
        Decimal("2.10"),
    )
    assert last.measurement.status is ValueStatus.REPORTED


def test_oni_rejects_unexpected_format() -> None:
    connector = NoaaOniConnector(make_source(source_id="noaa-cpc-oni"))
    with pytest.raises(SourceSchemaError):
        list(connector.parse(_artifact("noaa-cpc-oni", b"YEAR VALUE\n2026 1.0"), TEST_RUN))


def test_open_meteo_values_are_model_estimates_and_missing_days_stay_unknown() -> None:
    connector = OpenMeteoDailyConnector(
        make_source(source_id="open-meteo-precipitation"), "precipitation_sum", [GUAYAQUIL]
    )
    content = (FIXTURES / "open_meteo" / "precipitation_guayaquil.json").read_bytes()
    rain, dry, missing = _entities(connector, _artifact("open-meteo-precipitation", content, GUAYAQUIL_URL))
    assert (rain.location_id, rain.measurement.value, rain.measurement.unit) == ("guayaquil", Decimal("12.5"), "mm")
    assert rain.measurement.status is ValueStatus.ESTIMATED_BY_SOURCE
    assert dry.measurement.value == Decimal("0.0")
    assert missing.measurement.status is ValueStatus.UNKNOWN


def test_open_meteo_batches_locations_and_parses_returned_grid_cells() -> None:
    locations = tuple(
        Location(f"canton-{index:04}", f"Cantón {index}", str(index / 10), str(index / 100)) for index in range(51)
    )
    connector = OpenMeteoDailyConnector(
        make_source(source_id="open-meteo-precipitation"), "precipitation_sum", locations
    )
    start = datetime(2026, 1, 1, tzinfo=UTC)
    http = OpenMeteoBatchHttp()
    artifacts = list(
        connector.fetch(FetchRequest(start=start, end=start, params={"models": "era5"}), http, FixedClock())
    )
    records = [record for artifact in artifacts for record in connector.parse(artifact, TEST_RUN)]

    assert len(http.calls) == 2
    assert len(artifacts) == 2
    assert len(records) == 51
    assert http.calls[0]["latitude"].count(",") == 49
    assert http.calls[0]["start_date"] == "2026-01-01"
    assert records[0].payload["location_id"] == "canton-0000"
    assert records[0].payload["grid_latitude"] == 0
    assert records[-1].payload["location_id"] == "canton-0050"


def test_open_meteo_rejects_unknown_location() -> None:
    connector = OpenMeteoDailyConnector(
        make_source(source_id="open-meteo-precipitation"), "precipitation_sum", [GUAYAQUIL]
    )
    content = (FIXTURES / "open_meteo" / "precipitation_guayaquil.json").read_bytes()
    with pytest.raises(SourceSchemaError):
        list(
            connector.parse(
                _artifact("open-meteo-precipitation", content, "https://x.test/?latitude=1&longitude=2"), TEST_RUN
            )
        )


def test_gdacs_maps_hazard_types_and_keeps_alerts_as_attributes() -> None:
    connector = GdacsEventsConnector(make_source(source_id="gdacs-events"), "Ecuador")
    flood, quake = _entities(
        connector, _artifact("gdacs-events", (FIXTURES / "gdacs" / "ecuador.geojson").read_bytes())
    )
    assert isinstance(flood, PhysicalEvent)
    assert (flood.hazard_taxonomy_code, flood.country_iso3) == ("hydro.flood", "ECU")
    assert flood.event_end_utc == datetime(2026, 1, 10, tzinfo=UTC)
    assert flood.source_specific_attributes["alertlevel"] == "Orange"
    assert (quake.hazard_taxonomy_code, quake.primary_metric.value, quake.primary_metric.unit) == (
        "geo.earthquake",
        Decimal("4.6"),
        "M",
    )


def test_gdacs_no_content_means_no_events() -> None:
    connector = GdacsEventsConnector(make_source(source_id="gdacs-events"), "Ecuador")
    assert _entities(connector, _artifact("gdacs-events", b"")) == []
