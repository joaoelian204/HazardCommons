"""Casos de uso: orquestan puertos, nunca tecnologías concretas."""

from hazardcommons_core.application.build import BuildRelease
from hazardcommons_core.application.ingest import IngestResult, IngestSource, SourceNotIngestibleError
from hazardcommons_core.application.matching import MatchEvents, MatchResult
from hazardcommons_core.application.process import (
    NothingToProcessError,
    ProcessResult,
    ProcessSource,
    ValidationFailedError,
)

__all__ = [
    "BuildRelease",
    "IngestResult",
    "IngestSource",
    "MatchEvents",
    "MatchResult",
    "NothingToProcessError",
    "ProcessResult",
    "ProcessSource",
    "SourceNotIngestibleError",
    "ValidationFailedError",
]
