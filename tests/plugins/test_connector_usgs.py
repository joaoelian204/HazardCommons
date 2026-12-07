import json
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from hazardcommons_connector_usgs import UsgsEarthquakeConnector
from hazardcommons_connector_usgs.connector import MAX_RESULTS_PER_QUERY
from hazardcommons_core.domain import PhysicalEvent, SourceArtifact, ValueStatus
from hazardcommons_core.ports import FetchRequest, SourceSchemaError
from tests.conftest import FIXTURES, TEST_RUN, FakeHttp, FixedClock, make_source

FIXTURE_BYTES = (FIXTURES / "usgs" / "events.geojson").read_bytes()


def _connector(window: timedelta = timedelta(days=7)) -> UsgsEarthquakeConnector:
    return UsgsEarthquakeConnector(make_source(source_id="usgs-earthquakes"), window)


def _artifact(content: bytes = FIXTURE_BYTES) -> SourceArtifact:
    return SourceArtifact.from_bytes(
        source_id="usgs-earthquakes", url="https://example.test", retrieved_at=FixedClock().now(), content=content
    )


def _events() -> list[PhysicalEvent]:
    connector = _connector()
    return [
        event
        for record in connector.parse(_artifact(), TEST_RUN)
        for event in connector.normalize(record)
        if isinstance(event, PhysicalEvent)
    ]


def test_parse_preserves_original_ids_payload_and_provenance() -> None:
    records = list(_connector().parse(_artifact(), TEST_RUN))
    assert [record.source_record_id for record in records] == ["test0001", "test0002", "test0003"]
    assert records[0].payload["properties"]["place"] == "Synthetic place A"
    assert records[0].provenance.source_file_sha256 == _artifact().sha256
    assert records[1].provenance.source_published_at is None


def test_normalize_maps_time_coordinates_and_magnitude() -> None:
    first = _events()[0]
    assert first.event_start_utc == datetime(2026, 1, 1, tzinfo=UTC)
    assert (first.latitude, first.longitude) == (Decimal("-0.2"), Decimal("-78.5"))
    assert first.primary_metric.value == Decimal("4.6")
    assert first.primary_metric.unit == "mb"
    assert first.source_specific_attributes["depth_km"] == 10.0


def test_missing_magnitude_stays_unknown_never_zero() -> None:
    assert _events()[1].primary_metric.status is ValueStatus.UNKNOWN


def test_unmapped_types_are_flagged_not_forced() -> None:
    quarry = _events()[2]
    assert quarry.hazard_type == "quarry blast"
    assert quarry.hazard_taxonomy_code == "unmapped"


@pytest.mark.parametrize("content", [b"not json", b'{"type": "FeatureCollection"}'])
def test_schema_changes_are_reported(content: bytes) -> None:
    with pytest.raises(SourceSchemaError):
        list(_connector().parse(_artifact(content), TEST_RUN))


def test_fetch_splits_time_range_into_windows() -> None:
    http = FakeHttp(FIXTURE_BYTES)
    end = FixedClock().now()
    request = FetchRequest(start=end - timedelta(days=3), end=end)
    artifacts = list(_connector(timedelta(days=1)).fetch(request, http, FixedClock()))
    assert len(artifacts) == 3
    assert artifacts[0].request_params["format"] == "geojson"


def test_fetch_halves_window_when_result_limit_is_reached() -> None:
    saturated = json.dumps({"features": [{"id": str(index)} for index in range(MAX_RESULTS_PER_QUERY)]})

    class SaturatedThenSmallHttp(FakeHttp):
        def get(self, url, *, params=None, headers=None):  # type: ignore[no-untyped-def]
            self.body = saturated.encode() if len(self.calls) == 0 else FIXTURE_BYTES
            return super().get(url, params=params, headers=headers)

    end = FixedClock().now()
    request = FetchRequest(start=end - timedelta(days=1), end=end)
    artifacts = list(_connector().fetch(request, SaturatedThenSmallHttp(), FixedClock()))
    assert len(artifacts) == 2
