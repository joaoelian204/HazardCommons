"""Candidatos de emparejamiento entre pares de fuentes por hora de origen y distancia epicentral (haversine).

Búsqueda O(n log n) con bisección sobre tiempos ordenados. La puntuación es la media de cercanía temporal y espacial
(0-1, no es una probabilidad). Un par solo es `probable` si supera el umbral y es el único candidato de ambos eventos;
todo lo ambiguo queda `unresolved`. Nunca se emite `confirmed`: eso requiere referencia del proveedor o revisión humana.
"""

from __future__ import annotations

import math
from bisect import bisect_left, bisect_right
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import replace
from datetime import timedelta
from itertools import combinations
from typing import Any

from hazardcommons_core.domain import MatchDecision, PhysicalEvent
from hazardcommons_core.ports import MatchCandidate

METHOD = "spatiotemporal-window"
ALGORITHM_VERSION = "0.1.0"
EARTH_RADIUS_KM = 6371.0088


def haversine_km(event_a: PhysicalEvent, event_b: PhysicalEvent) -> float:
    lat_a, lon_a, lat_b, lon_b = (
        math.radians(float(coordinate))
        for coordinate in (event_a.latitude, event_a.longitude, event_b.latitude, event_b.longitude)
    )
    half_chord = (
        math.sin((lat_b - lat_a) / 2) ** 2 + math.cos(lat_a) * math.cos(lat_b) * math.sin((lon_b - lon_a) / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(half_chord))


def _is_located(event: PhysicalEvent) -> bool:
    return event.latitude is not None and event.longitude is not None


def _magnitude_delta(event_a: PhysicalEvent, event_b: PhysicalEvent) -> float | None:
    magnitude_a, magnitude_b = event_a.primary_metric.value, event_b.primary_metric.value
    return None if magnitude_a is None or magnitude_b is None else round(abs(float(magnitude_a - magnitude_b)), 3)


class SpatiotemporalMatcher:
    def propose(
        self, events_by_source: Mapping[str, Sequence[PhysicalEvent]], *, thresholds: Mapping[str, Any]
    ) -> Iterator[MatchCandidate]:
        max_time_delta = timedelta(seconds=float(thresholds["max_time_delta_seconds"]))
        max_distance_km = float(thresholds["max_distance_km"])
        probable_min_score = float(thresholds.get("probable_min_score", 0.8))

        proposals = [
            candidate
            for source_a, source_b in combinations(sorted(events_by_source), 2)
            for candidate in self._pair_sources(
                source_a=source_a,
                events_a=events_by_source[source_a],
                source_b=source_b,
                events_b=events_by_source[source_b],
                max_time_delta=max_time_delta,
                max_distance_km=max_distance_km,
            )
        ]
        candidates_per_event = Counter(
            event_id for candidate in proposals for event_id in (candidate.event_a_id, candidate.event_b_id)
        )
        for candidate in proposals:
            is_unambiguous = (
                candidates_per_event[candidate.event_a_id] == candidates_per_event[candidate.event_b_id] == 1
            )
            is_probable = is_unambiguous and (candidate.score or 0.0) >= probable_min_score
            yield replace(candidate, decision=MatchDecision.PROBABLE if is_probable else MatchDecision.UNRESOLVED)

    @staticmethod
    def _pair_sources(
        *,
        source_a: str,
        events_a: Sequence[PhysicalEvent],
        source_b: str,
        events_b: Sequence[PhysicalEvent],
        max_time_delta: timedelta,
        max_distance_km: float,
    ) -> Iterator[MatchCandidate]:
        sorted_b = sorted(filter(_is_located, events_b), key=lambda event: event.event_start_utc)
        start_times_b = [event.event_start_utc for event in sorted_b]
        for event_a in filter(_is_located, events_a):
            first = bisect_left(start_times_b, event_a.event_start_utc - max_time_delta)
            last = bisect_right(start_times_b, event_a.event_start_utc + max_time_delta)
            for event_b in sorted_b[first:last]:
                if event_a.hazard_taxonomy_code != event_b.hazard_taxonomy_code:
                    continue
                distance_km = haversine_km(event_a, event_b)
                if distance_km > max_distance_km:
                    continue
                time_delta_seconds = abs((event_a.event_start_utc - event_b.event_start_utc).total_seconds())
                time_closeness = 1 - time_delta_seconds / max_time_delta.total_seconds()
                space_closeness = 1 - distance_km / max_distance_km
                yield MatchCandidate(
                    event_a_id=event_a.event_id,
                    event_a_source_id=source_a,
                    event_b_id=event_b.event_id,
                    event_b_source_id=source_b,
                    method=METHOD,
                    algorithm_version=ALGORITHM_VERSION,
                    score=round((time_closeness + space_closeness) / 2, 4),
                    evidence={
                        "time_delta_seconds": round(time_delta_seconds, 3),
                        "distance_km": round(distance_km, 3),
                        "magnitude_delta": _magnitude_delta(event_a, event_b),
                    },
                )
