"""Modelo de dominio canónico. Python puro, sin E/S."""

from hazardcommons_core.domain.documents import DocumentQualityFlag, SituationReport
from hazardcommons_core.domain.events import IdentityStatus, PhysicalEvent
from hazardcommons_core.domain.figures import ReportedFigure
from hazardcommons_core.domain.impacts import ImpactRecord
from hazardcommons_core.domain.provenance import Provenance
from hazardcommons_core.domain.records import ArtifactRef, SourceArtifact, SourceRecord
from hazardcommons_core.domain.relationships import (
    CausalClaimStatus,
    EventRelationship,
    EventSourceLink,
    MatchDecision,
    ReviewStatus,
)
from hazardcommons_core.domain.releases import DatasetEntry, ReleaseManifest, Transformation
from hazardcommons_core.domain.series import NormalizedEntity, SeriesObservation
from hazardcommons_core.domain.sources import (
    INGESTIBLE_STATUSES,
    AccessMethod,
    Permission,
    Source,
    SourceStatus,
)
from hazardcommons_core.domain.territory import TerritorialUnit
from hazardcommons_core.domain.values import Measured, ValueStatus, sha256_hex

__all__ = [
    "INGESTIBLE_STATUSES",
    "AccessMethod",
    "ArtifactRef",
    "CausalClaimStatus",
    "DatasetEntry",
    "DocumentQualityFlag",
    "EventRelationship",
    "EventSourceLink",
    "IdentityStatus",
    "ImpactRecord",
    "MatchDecision",
    "Measured",
    "NormalizedEntity",
    "Permission",
    "PhysicalEvent",
    "Provenance",
    "ReleaseManifest",
    "ReportedFigure",
    "ReviewStatus",
    "SeriesObservation",
    "SituationReport",
    "Source",
    "SourceArtifact",
    "SourceRecord",
    "SourceStatus",
    "TerritorialUnit",
    "Transformation",
    "ValueStatus",
    "sha256_hex",
]
