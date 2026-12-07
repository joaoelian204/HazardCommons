"""Proyección entre entidades del dominio y filas tabulares según los contratos de `domain.contracts`."""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import datetime
from decimal import Decimal
from typing import Any

from hazardcommons_core.domain.contracts import SCHEMA_VERSION
from hazardcommons_core.domain.documents import SituationReport
from hazardcommons_core.domain.events import IdentityStatus, PhysicalEvent
from hazardcommons_core.domain.figures import ReportedFigure
from hazardcommons_core.domain.provenance import Provenance
from hazardcommons_core.domain.releases import Transformation
from hazardcommons_core.domain.series import SeriesObservation
from hazardcommons_core.domain.territory import TerritorialUnit
from hazardcommons_core.domain.values import Measured, ValueStatus, sha256_hex
from hazardcommons_core.ports.matching import MatchCandidate


def to_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)


def _as_float(value: Decimal | None) -> float | None:
    return None if value is None else float(value)


def _as_decimal(value: float | None) -> Decimal | None:
    return None if value is None else Decimal(str(value))


def physical_event_row(event: PhysicalEvent, provenance: Provenance) -> dict[str, Any]:
    metric = event.primary_metric
    return {
        "event_id": event.event_id,
        "hazard_taxonomy_code": event.hazard_taxonomy_code,
        "hazard_type": event.hazard_type,
        "identity_status": str(event.identity_status),
        "event_start_utc": event.event_start_utc,
        "event_end_utc": event.event_end_utc,
        "latitude": _as_float(event.latitude),
        "longitude": _as_float(event.longitude),
        "country_iso3": event.country_iso3,
        "primary_metric_value": _as_float(metric.value),
        "primary_metric_status": str(metric.status),
        "primary_metric_unit": metric.unit,
        "source_specific_attributes": to_json(event.source_specific_attributes),
        "source_id": provenance.source_id,
        "source_record_id": provenance.source_record_id,
        "source_record_url": provenance.source_record_url,
        "source_published_at": provenance.source_published_at,
        "retrieved_at": provenance.retrieved_at,
        "source_file_sha256": provenance.source_file_sha256,
        "pipeline_version": provenance.pipeline_version,
        "schema_version": SCHEMA_VERSION,
    }


def series_observation_row(observation: SeriesObservation, provenance: Provenance) -> dict[str, Any]:
    measurement = observation.measurement
    return {
        "observation_id": observation.observation_id,
        "series_id": observation.series_id,
        "variable": observation.variable,
        "period_start": observation.period_start,
        "period_end": observation.period_end,
        "value": _as_float(measurement.value),
        "value_status": str(measurement.status),
        "unit": measurement.unit,
        "location_id": observation.location_id,
        "latitude": _as_float(observation.latitude),
        "longitude": _as_float(observation.longitude),
        "attributes": to_json(observation.attributes),
        "source_id": provenance.source_id,
        "source_record_id": provenance.source_record_id,
        "source_record_url": provenance.source_record_url,
        "retrieved_at": provenance.retrieved_at,
        "source_file_sha256": provenance.source_file_sha256,
        "pipeline_version": provenance.pipeline_version,
        "schema_version": SCHEMA_VERSION,
    }


def situation_report_row(report: SituationReport, provenance: Provenance) -> dict[str, Any]:
    return {
        "document_id": report.document_id,
        "title": report.title,
        "territory": report.territory,
        "province": report.province,
        "territorial_scope": report.territorial_scope,
        "report_number": report.report_number,
        "period_start": report.period_start,
        "period_end": report.period_end,
        "document_url": report.document_url,
        "document_format": report.document_format,
        "published_at": report.published_at,
        "modified_at": report.modified_at,
        "collection_title": report.collection_title,
        "collection_url": report.collection_url,
        "quality_flags": to_json([str(flag) for flag in report.quality_flags]),
        "source_id": provenance.source_id,
        "source_record_id": provenance.source_record_id,
        "retrieved_at": provenance.retrieved_at,
        "source_file_sha256": provenance.source_file_sha256,
        "pipeline_version": provenance.pipeline_version,
        "schema_version": SCHEMA_VERSION,
    }


def territorial_unit_row(unit: TerritorialUnit, provenance: Provenance) -> dict[str, Any]:
    return {
        "unit_id": unit.unit_id,
        "code": unit.code,
        "name": unit.name,
        "level": unit.level,
        "parent_code": unit.parent_code,
        "parent_name": unit.parent_name,
        "reference_latitude": _as_float(unit.reference_latitude),
        "reference_longitude": _as_float(unit.reference_longitude),
        "reference_point_method": unit.reference_point_method,
        "boundary_version": unit.boundary_version,
        "area_km2": unit.area_km2,
        "source_id": provenance.source_id,
        "source_record_id": provenance.source_record_id,
        "retrieved_at": provenance.retrieved_at,
        "source_file_sha256": provenance.source_file_sha256,
        "pipeline_version": provenance.pipeline_version,
        "schema_version": SCHEMA_VERSION,
    }


def reported_figure_row(
    figure: ReportedFigure,
    *,
    document_url: str,
    document_sha256: str,
    extracted_at: datetime,
    transformation_id: str,
) -> dict[str, Any]:
    return {
        "figure_id": figure.figure_id,
        "document_id": figure.document_id,
        "indicator": figure.indicator,
        "indicator_label": figure.indicator_label,
        "value": _as_float(figure.measurement.value),
        "unit": figure.measurement.unit,
        "value_status": str(figure.measurement.status),
        "source_note": figure.source_note,
        "territory": figure.territory,
        "province": figure.province,
        "territorial_scope": figure.territorial_scope,
        "period_start": figure.period_start,
        "period_end": figure.period_end,
        "page_number": figure.page_number,
        "evidence": figure.evidence,
        "document_url": document_url,
        "document_sha256": document_sha256,
        "extracted_at": extracted_at,
        "transformation_id": transformation_id,
    }


def physical_event_from_row(row: Mapping[str, Any]) -> PhysicalEvent:
    return PhysicalEvent(
        event_id=row["event_id"],
        hazard_taxonomy_code=row["hazard_taxonomy_code"],
        hazard_type=row["hazard_type"],
        event_start_utc=row["event_start_utc"],
        identity_status=IdentityStatus(row["identity_status"]),
        event_end_utc=row["event_end_utc"],
        latitude=_as_decimal(row["latitude"]),
        longitude=_as_decimal(row["longitude"]),
        country_iso3=row["country_iso3"],
        primary_metric=Measured(
            _as_decimal(row["primary_metric_value"]),
            ValueStatus(row["primary_metric_status"]),
            row["primary_metric_unit"],
        ),
        source_specific_attributes=json.loads(row["source_specific_attributes"]),
    )


def match_candidate_row(
    candidate: MatchCandidate, thresholds: Mapping[str, Any], transformation_id: str
) -> dict[str, Any]:
    evidence = candidate.evidence
    return {
        "candidate_id": sha256_hex(
            f"{candidate.event_a_id}|{candidate.event_b_id}|{candidate.algorithm_version}".encode()
        )[:16],
        "event_a_id": candidate.event_a_id,
        "event_a_source_id": candidate.event_a_source_id,
        "event_b_id": candidate.event_b_id,
        "event_b_source_id": candidate.event_b_source_id,
        "method": candidate.method,
        "algorithm_version": candidate.algorithm_version,
        "score": candidate.score,
        "decision": str(candidate.decision),
        "time_delta_seconds": float(evidence["time_delta_seconds"]),
        "distance_km": float(evidence["distance_km"]),
        "magnitude_delta": evidence.get("magnitude_delta"),
        "thresholds": to_json(thresholds),
        "transformation_id": transformation_id,
    }


def transformation_row(transformation: Transformation) -> dict[str, Any]:
    return {
        "transformation_id": transformation.transformation_id,
        "operation_name": transformation.operation_name,
        "pipeline_version": transformation.pipeline_version,
        "schema_version": transformation.schema_version,
        "executed_at": transformation.executed_at,
        "operation_parameters": to_json(transformation.operation_parameters),
        "input_fingerprints": to_json(transformation.input_fingerprints),
        "output_fingerprints": to_json(transformation.output_fingerprints),
        "validation_summary": transformation.validation_summary,
    }
