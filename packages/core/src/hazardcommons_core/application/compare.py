"""Caso de uso: comparación entre dos releases publicadas (registros añadidos, eliminados y campos modificados por dataset)."""

from __future__ import annotations

from dataclasses import dataclass

from hazardcommons_core.application.diffing import RowSetDiff, diff_row_sets
from hazardcommons_core.domain.contracts import (
    FIGURE_REVIEWS,
    MATCH_CANDIDATES,
    MATCH_REVIEWS,
    PHYSICAL_EVENTS,
    REPORTED_FIGURES,
    SERIES_OBSERVATIONS,
    SITUATION_REPORTS,
    SOURCE_RECORD_CHANGES,
    TERRITORIAL_UNITS,
    TRANSFORMATIONS,
)
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.publishing import Publisher
from hazardcommons_core.ports.storage import TableStore

KEY_BY_DATASET = {
    PHYSICAL_EVENTS: "event_id",
    MATCH_CANDIDATES: "candidate_id",
    TRANSFORMATIONS: "transformation_id",
    SOURCE_RECORD_CHANGES: "change_id",
    MATCH_REVIEWS: "review_id",
    SERIES_OBSERVATIONS: "observation_id",
    SITUATION_REPORTS: "document_id",
    TERRITORIAL_UNITS: "unit_id",
    REPORTED_FIGURES: "figure_id",
    FIGURE_REVIEWS: "review_id",
}
PROCESSING_METADATA_FIELDS = frozenset({"retrieved_at", "source_file_sha256", "pipeline_version", "transformation_id"})


@dataclass(frozen=True, slots=True)
class ReleaseDiff:
    dataset_id: str
    release_before: str
    release_after: str
    diff: RowSetDiff


class CompareReleases:
    def __init__(self, registry: Registry) -> None:
        self._registry = registry

    def run(self, release_before: str, release_after: str, dataset_id: str = PHYSICAL_EVENTS) -> ReleaseDiff:
        if dataset_id not in KEY_BY_DATASET:
            raise LookupError(f"No se sabe comparar '{dataset_id}'. Datasets: {', '.join(KEY_BY_DATASET)}.")
        diff = diff_row_sets(
            self._rows(release_before, dataset_id),
            self._rows(release_after, dataset_id),
            key=KEY_BY_DATASET[dataset_id],
            ignored_fields=PROCESSING_METADATA_FIELDS,
        )
        return ReleaseDiff(dataset_id, release_before, release_after, diff)

    def _rows(self, release: str, dataset_id: str) -> list[dict]:
        table = self._registry.resolve(Publisher).release_tables(release).get(dataset_id)
        return [] if table is None else [dict(row) for row in self._registry.resolve(TableStore).read(table)]
