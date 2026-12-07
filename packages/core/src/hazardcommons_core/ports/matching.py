"""Emparejamiento entre fuentes: propone candidatos con su evidencia; nunca fusiona ni confirma automáticamente."""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from hazardcommons_core.domain.events import PhysicalEvent
from hazardcommons_core.domain.relationships import MatchDecision


@dataclass(frozen=True, slots=True)
class MatchCandidate:
    event_a_id: str
    event_a_source_id: str
    event_b_id: str
    event_b_source_id: str
    method: str
    algorithm_version: str
    score: float | None = None
    decision: MatchDecision = MatchDecision.UNRESOLVED
    evidence: Mapping[str, Any] = field(default_factory=dict)


@runtime_checkable
class EventMatcher(Protocol):
    def propose(
        self, events_by_source: Mapping[str, Sequence[PhysicalEvent]], *, thresholds: Mapping[str, Any]
    ) -> Iterator[MatchCandidate]: ...
