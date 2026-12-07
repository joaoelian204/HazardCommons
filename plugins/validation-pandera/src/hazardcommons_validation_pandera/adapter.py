"""Validación con Pandera (backend Polars): nulabilidad y columnas salen del contrato del core; los rangos físicos y enums se añaden aquí."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

import pandera.polars as pa
import polars as pl
from pandera.errors import SchemaErrors

from hazardcommons_core.domain import MatchDecision, ValueStatus
from hazardcommons_core.domain.contracts import (
    DATASET_CONTRACTS,
    ENSO_PHASES,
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
from hazardcommons_core.ports import ValidationIssue, ValidationReport

DOMAIN_CHECKS: dict[str, list[pa.Check]] = {
    "latitude": [pa.Check.in_range(-90, 90)],
    "longitude": [pa.Check.in_range(-180, 180)],
    "reference_latitude": [pa.Check.in_range(-90, 90)],
    "reference_longitude": [pa.Check.in_range(-180, 180)],
    "area_km2": [pa.Check.gt(0)],
    "page_number": [pa.Check.ge(1)],
    "primary_metric_status": [pa.Check.isin([status.value for status in ValueStatus])],
    "score": [pa.Check.in_range(0, 1)],
    "decision": [pa.Check.isin([decision.value for decision in MatchDecision])],
    "distance_km": [pa.Check.ge(0)],
    "time_delta_seconds": [pa.Check.ge(0)],
    "attributed_to": [pa.Check.isin(["source"])],
    "value_status": [pa.Check.isin([status.value for status in ValueStatus])],
    "phase": [pa.Check.isin(["el_nino", "la_nina", "neutral"])],
}
UNIQUE_COLUMNS_BY_DATASET: dict[str, frozenset[str]] = {
    PHYSICAL_EVENTS: frozenset({"event_id"}),
    MATCH_CANDIDATES: frozenset({"candidate_id"}),
    TRANSFORMATIONS: frozenset({"transformation_id"}),
    SOURCE_RECORD_CHANGES: frozenset({"change_id"}),
    MATCH_REVIEWS: frozenset({"review_id"}),
    SERIES_OBSERVATIONS: frozenset({"observation_id"}),
    ENSO_PHASES: frozenset({"season_id"}),
    SITUATION_REPORTS: frozenset({"document_id"}),
    TERRITORIAL_UNITS: frozenset({"unit_id"}),
    REPORTED_FIGURES: frozenset({"figure_id"}),
    FIGURE_REVIEWS: frozenset({"review_id"}),
}


def build_schema(dataset_id: str, *, strict: bool) -> pa.DataFrameSchema:
    columns = {
        column.name: pa.Column(
            checks=DOMAIN_CHECKS.get(column.name, []),
            nullable=column.nullable,
            unique=column.name in UNIQUE_COLUMNS_BY_DATASET.get(dataset_id, frozenset()),
        )
        for column in DATASET_CONTRACTS[dataset_id]
    }
    return pa.DataFrameSchema(columns, strict=strict, name=dataset_id)


def _issues_from(errors: SchemaErrors) -> tuple[ValidationIssue, ...]:
    return tuple(
        ValidationIssue(rule=f"{reason_code}:{entry.get('check')}", message=str(entry.get("error")))
        for reason_codes in errors.message.values()
        for reason_code, entries in reason_codes.items()
        for entry in entries
    )


class PanderaValidator:
    def __init__(self, *, strict: bool) -> None:
        self._strict = strict

    def validate(self, dataset_id: str, rows: Iterable[Mapping[str, Any]]) -> ValidationReport:
        materialized_rows = list(rows)
        if dataset_id not in DATASET_CONTRACTS:
            missing_contract = ValidationIssue("contract", f"No hay contrato para '{dataset_id}'.")
            return ValidationReport(dataset_id, len(materialized_rows), (missing_contract,))
        if not materialized_rows:
            empty = ValidationIssue("empty", "El dataset no tiene filas.", severity="warning")
            return ValidationReport(dataset_id, 0, (empty,))

        frame = pl.DataFrame(materialized_rows, infer_schema_length=None)
        try:
            build_schema(dataset_id, strict=self._strict).validate(frame, lazy=True)
        except SchemaErrors as errors:
            return ValidationReport(dataset_id, frame.height, _issues_from(errors))
        return ValidationReport(dataset_id, frame.height)
