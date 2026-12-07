from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from hazardcommons_core.domain import MatchDecision, Measured, PhysicalEvent, ValueStatus
from hazardcommons_core.ports import EventMatcher
from hazardcommons_matching_spatiotemporal import SpatiotemporalMatcher, haversine_km
from tests.contracts.event_matcher import EventMatcherContract

ORIGIN = datetime(2026, 1, 1, tzinfo=UTC)
THRESHOLDS = {"max_time_delta_seconds": 60, "max_distance_km": 100, "probable_min_score": 0.7}


class TestSpatiotemporalMatcherContract(EventMatcherContract):
    @pytest.fixture
    def matcher(self) -> SpatiotemporalMatcher:
        return SpatiotemporalMatcher()


def _event(
    event_id: str, seconds: float = 0, lat: str = "0", lon: str = "0", taxonomy: str = "geo.earthquake"
) -> PhysicalEvent:
    return PhysicalEvent(
        event_id=event_id,
        hazard_taxonomy_code=taxonomy,
        hazard_type="earthquake",
        event_start_utc=ORIGIN + timedelta(seconds=seconds),
        latitude=Decimal(lat),
        longitude=Decimal(lon),
        primary_metric=Measured(Decimal("4.0"), ValueStatus.OBSERVED, "mb"),
    )


def _propose(events_by_source: dict[str, list[PhysicalEvent]]):  # type: ignore[no-untyped-def]
    return list(SpatiotemporalMatcher().propose(events_by_source, thresholds=THRESHOLDS))


def test_implements_port() -> None:
    assert isinstance(SpatiotemporalMatcher(), EventMatcher)


def test_haversine_one_degree_at_equator() -> None:
    assert haversine_km(_event("a"), _event("b", lon="1")) == pytest.approx(111.19, abs=0.05)


def test_close_unique_pair_is_probable_never_confirmed() -> None:
    (candidate,) = _propose({"s1": [_event("a")], "s2": [_event("b", seconds=2, lat="0.05")]})
    assert candidate.decision is MatchDecision.PROBABLE
    assert candidate.evidence["distance_km"] < 10
    assert 0 <= (candidate.score or 0) <= 1


def test_ambiguous_pairs_stay_unresolved() -> None:
    candidates = _propose({"s1": [_event("a")], "s2": [_event("b1", seconds=1), _event("b2", seconds=2)]})
    assert {candidate.decision for candidate in candidates} == {MatchDecision.UNRESOLVED}


@pytest.mark.parametrize(
    "other",
    [
        _event("far-in-time", seconds=120),
        _event("far-in-space", lat="5"),
        _event("other-hazard", taxonomy="unmapped"),
    ],
)
def test_events_outside_thresholds_are_not_proposed(other: PhysicalEvent) -> None:
    assert _propose({"s1": [_event("a")], "s2": [other]}) == []


def test_never_pairs_events_of_the_same_source() -> None:
    assert _propose({"s1": [_event("a"), _event("b", seconds=1)]}) == []
