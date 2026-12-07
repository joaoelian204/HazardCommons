"""Reusable behavioral contract for conservative event matchers."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

from hazardcommons_core.domain import MatchDecision, Measured, PhysicalEvent, ValueStatus
from hazardcommons_core.ports import EventMatcher

ORIGIN = datetime(2026, 1, 1, tzinfo=UTC)
THRESHOLDS = {"max_time_delta_seconds": 60, "max_distance_km": 100, "probable_min_score": 0.7}


def event(
    event_id: str,
    *,
    seconds: float = 0,
    latitude: str = "0",
    longitude: str = "0",
    hazard: str = "geo.earthquake",
) -> PhysicalEvent:
    return PhysicalEvent(
        event_id=event_id,
        hazard_taxonomy_code=hazard,
        hazard_type="earthquake",
        event_start_utc=ORIGIN + timedelta(seconds=seconds),
        latitude=Decimal(latitude),
        longitude=Decimal(longitude),
        primary_metric=Measured(Decimal("4.0"), ValueStatus.OBSERVED, "mb"),
    )


class EventMatcherContract:
    def test_implements_port(self, matcher: EventMatcher) -> None:
        assert isinstance(matcher, EventMatcher)

    def test_proposes_unique_close_pair_without_auto_confirmation(self, matcher: EventMatcher) -> None:
        candidates = list(
            matcher.propose(
                {"source-a": [event("a")], "source-b": [event("b", seconds=2, latitude="0.05")]},
                thresholds=THRESHOLDS,
            )
        )

        assert len(candidates) == 1
        candidate = candidates[0]
        assert (candidate.event_a_id, candidate.event_b_id) == ("a", "b")
        assert candidate.decision is MatchDecision.PROBABLE
        assert candidate.decision is not MatchDecision.CONFIRMED
        assert candidate.score is not None and 0 <= candidate.score <= 1

    def test_ambiguous_pairs_are_unresolved(self, matcher: EventMatcher) -> None:
        candidates = list(
            matcher.propose(
                {"source-a": [event("a")], "source-b": [event("b1", seconds=1), event("b2", seconds=2)]},
                thresholds=THRESHOLDS,
            )
        )
        assert candidates
        assert all(candidate.decision is MatchDecision.UNRESOLVED for candidate in candidates)

    def test_does_not_pair_same_source_or_events_outside_thresholds(self, matcher: EventMatcher) -> None:
        same_source = list(matcher.propose({"source-a": [event("a"), event("b", seconds=1)]}, thresholds=THRESHOLDS))
        distant = list(
            matcher.propose(
                {"source-a": [event("a")], "source-b": [event("far", latitude="5")]},
                thresholds=THRESHOLDS,
            )
        )
        assert same_source == []
        assert distant == []


__all__ = ["EventMatcherContract"]
