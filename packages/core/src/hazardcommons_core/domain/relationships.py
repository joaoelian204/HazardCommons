"""Vínculos entre eventos y fuentes, y relaciones entre eventos. Asociar no es causar."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from enum import StrEnum


class MatchDecision(StrEnum):
    CONFIRMED = "confirmed"
    PROBABLE = "probable"
    REJECTED = "rejected"
    UNRESOLVED = "unresolved"


class ReviewStatus(StrEnum):
    AUTOMATIC = "automatic"
    PENDING_REVIEW = "pending_review"
    REVIEWED = "reviewed"


class CausalClaimStatus(StrEnum):
    NOT_ESTABLISHED = "not_established"
    STATED_BY_SOURCE = "stated_by_source"
    SUPPORTED_BY_METHOD = "supported_by_method"


@dataclass(frozen=True, slots=True)
class EventSourceLink:
    event_id: str
    source_record_key: str
    link_method: str
    created_by_pipeline_version: str
    review_status: ReviewStatus = ReviewStatus.AUTOMATIC
    link_confidence: float | None = None
    evidence_reference: str | None = None


@dataclass(frozen=True, slots=True)
class EventRelationship:
    relationship_id: str
    event_a_id: str
    event_b_id: str
    relationship_type: str
    relationship_method: str
    temporal_distance: timedelta | None = None
    spatial_distance_km: float | None = None
    evidence_reference: str | None = None
    confidence_level: float | None = None
    review_status: ReviewStatus = ReviewStatus.AUTOMATIC
    causal_claim_status: CausalClaimStatus = CausalClaimStatus.NOT_ESTABLISHED
