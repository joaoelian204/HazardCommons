"""Caso de uso silver -> silver: propone pares de eventos que podrían ser el mismo evento físico en fuentes distintas."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from hazardcommons_core.application.lineage import LineageRecorder, silver_path, summarize
from hazardcommons_core.application.process import NothingToProcessError, ValidationFailedError
from hazardcommons_core.application.rows import match_candidate_row, physical_event_from_row
from hazardcommons_core.domain.contracts import MATCH_CANDIDATES, PHYSICAL_EVENTS
from hazardcommons_core.domain.events import PhysicalEvent
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.connector import RunContext
from hazardcommons_core.ports.matching import EventMatcher
from hazardcommons_core.ports.storage import TableRef, TableStore
from hazardcommons_core.ports.validation import Validator

MINIMUM_SOURCES_TO_MATCH = 2


@dataclass(frozen=True, slots=True)
class MatchResult:
    events_by_source: Mapping[str, int]
    table: TableRef
    transformation_id: str


class MatchEvents:
    def __init__(self, registry: Registry, run: RunContext, thresholds: Mapping[str, Any]) -> None:
        self._registry = registry
        self._run = run
        self._thresholds = dict(thresholds)

    def run(self) -> MatchResult:
        tables = self._registry.resolve(TableStore)
        silver_parts = tables.list(silver_path(PHYSICAL_EVENTS))
        events_by_source = self._events_by_source(tables, silver_parts)
        if len(events_by_source) < MINIMUM_SOURCES_TO_MATCH:
            raise NothingToProcessError(
                f"Se necesitan al menos {MINIMUM_SOURCES_TO_MATCH} fuentes procesadas; hay {len(events_by_source)}."
            )

        lineage = LineageRecorder(self._registry, self._run)
        pending = lineage.start("match_events", self._thresholds, [part.sha256 for part in silver_parts])
        candidates = self._registry.resolve(EventMatcher).propose(events_by_source, thresholds=self._thresholds)
        rows = [match_candidate_row(candidate, self._thresholds, pending.transformation_id) for candidate in candidates]

        report = self._registry.resolve(Validator).validate(MATCH_CANDIDATES, rows)
        if not report.passed:
            raise ValidationFailedError(report)
        table = tables.write(silver_path(MATCH_CANDIDATES), rows)
        lineage.finish(pending, [table.sha256], summarize(report))
        return MatchResult(
            {source_id: len(events) for source_id, events in events_by_source.items()},
            table,
            pending.transformation_id,
        )

    @staticmethod
    def _events_by_source(tables: TableStore, parts: list[TableRef]) -> dict[str, list[PhysicalEvent]]:
        events_by_source: dict[str, list[PhysicalEvent]] = defaultdict(list)
        for part in parts:
            for row in tables.read(part):
                events_by_source[row["source_id"]].append(physical_event_from_row(row))
        return dict(events_by_source)
