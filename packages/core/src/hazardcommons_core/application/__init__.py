"""Casos de uso: orquestan puertos, nunca tecnologías concretas."""

from hazardcommons_core.application.build import BuildRelease
from hazardcommons_core.application.changes import ChangesResult, TrackSourceChanges
from hazardcommons_core.application.citations import Citation, CiteRelease
from hazardcommons_core.application.compare import CompareReleases, ReleaseDiff
from hazardcommons_core.application.ingest import IngestResult, IngestSource, SourceNotIngestibleError
from hazardcommons_core.application.matching import MatchEvents, MatchResult
from hazardcommons_core.application.process import (
    NothingToProcessError,
    ProcessResult,
    ProcessSource,
    ValidationFailedError,
)
from hazardcommons_core.application.review import InvalidReviewError, ReviewMatch, ReviewResult

__all__ = [
    "BuildRelease",
    "ChangesResult",
    "Citation",
    "CiteRelease",
    "CompareReleases",
    "IngestResult",
    "IngestSource",
    "InvalidReviewError",
    "MatchEvents",
    "MatchResult",
    "NothingToProcessError",
    "ProcessResult",
    "ProcessSource",
    "ReleaseDiff",
    "ReviewMatch",
    "ReviewResult",
    "SourceNotIngestibleError",
    "TrackSourceChanges",
    "ValidationFailedError",
]
