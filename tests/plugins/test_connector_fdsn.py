from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from hazardcommons_connector_fdsn import FdsnTextConnector
from hazardcommons_core.domain import PhysicalEvent, SourceArtifact, ValueStatus
from hazardcommons_core.ports import FetchRequest, SourceSchemaError
from tests.conftest import FIXTURES, TEST_RUN, FakeHttp, FixedClock, make_source

FIXTURE_BYTES = (FIXTURES / "fdsn" / "events.txt").read_bytes()


def _connector(max_results: int = 20_000) -> FdsnTextConnector:
    return FdsnTextConnector(make_source(source_id="emsc-earthquakes"), timedelta(days=7), max_results)


def _artifact(content: bytes = FIXTURE_BYTES) -> SourceArtifact:
    return SourceArtifact.from_bytes(
        source_id="emsc-earthquakes", url="https://example.test", retrieved_at=FixedClock().now(), content=content
    )


def _events(content: bytes = FIXTURE_BYTES) -> list[PhysicalEvent]:
    connector = _connector()
    return [
        event
        for record in connector.parse(_artifact(content), TEST_RUN)
        for event in connector.normalize(record)
        if isinstance(event, PhysicalEvent)
    ]


def test_parses_text_format_and_preserves_contributor() -> None:
    first = _events()[0]
    assert first.event_id == "emsc-earthquakes:synth_e1"
    assert first.event_start_utc == datetime(2026, 1, 1, 0, 0, 3, 500_000, tzinfo=UTC)
    assert first.primary_metric.value == Decimal("4.5")
    assert first.source_specific_attributes["Author"] == "QUI"
    assert first.source_specific_attributes["event_type_assumed"] is True


def test_missing_magnitude_stays_unknown() -> None:
    assert _events()[2].primary_metric.status is ValueStatus.UNKNOWN


def test_empty_response_means_no_events() -> None:
    assert _events(b"") == []


@pytest.mark.parametrize("content", [b"EventID|Time\n1|2026", b"#EventID|Time\n1|2026-01-01"])
def test_unexpected_format_is_reported(content: bytes) -> None:
    with pytest.raises(SourceSchemaError):
        list(_connector().parse(_artifact(content), TEST_RUN))


def test_fetch_uses_fdsn_text_parameters() -> None:
    http = FakeHttp(FIXTURE_BYTES)
    end = FixedClock().now()
    (artifact,) = _connector().fetch(FetchRequest(start=end - timedelta(days=1), end=end), http, FixedClock())
    assert artifact.request_params["format"] == "text"
    assert artifact.request_params["starttime"] == "2025-12-31T00:00:00"


def test_fetch_halves_window_when_limit_is_reached() -> None:
    http = FakeHttp(FIXTURE_BYTES)
    end = FixedClock().now()
    artifacts = list(
        _connector(max_results=3).fetch(FetchRequest(start=end - timedelta(hours=2), end=end), http, FixedClock())
    )
    assert len(artifacts) == 2
