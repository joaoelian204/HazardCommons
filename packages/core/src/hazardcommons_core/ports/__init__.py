"""Puertos: contratos que el core necesita y que los plugins implementan.

Cada puerto es un ``typing.Protocol``. El core nunca sabe qué tecnología lo
satisface; solo el kernel conoce qué plugin está enlazado a cada puerto.
Catálogo completo: docs/arquitectura/puertos.md.
"""

from hazardcommons_core.ports.catalog import SourceCatalog
from hazardcommons_core.ports.clock import Clock, SystemClock
from hazardcommons_core.ports.connector import FetchRequest, RunContext, SourceConnector, SourceSchemaError
from hazardcommons_core.ports.documents import (
    DocumentExtractionError,
    DocumentTextExtractor,
    ParsedFigure,
    ReportFigureParser,
)
from hazardcommons_core.ports.http import HttpClient, HttpResponse, HttpStatusError
from hazardcommons_core.ports.matching import EventMatcher, MatchCandidate
from hazardcommons_core.ports.publishing import Publisher, ReleaseExistsError, ReleaseNotFoundError, StagedRelease
from hazardcommons_core.ports.query import QueryEngine, QueryError
from hazardcommons_core.ports.storage import ArtifactStore, TableRef, TableStore
from hazardcommons_core.ports.validation import ValidationIssue, ValidationReport, Validator

__all__ = [
    "ArtifactStore",
    "Clock",
    "DocumentExtractionError",
    "DocumentTextExtractor",
    "EventMatcher",
    "FetchRequest",
    "HttpClient",
    "HttpResponse",
    "HttpStatusError",
    "MatchCandidate",
    "ParsedFigure",
    "Publisher",
    "QueryEngine",
    "QueryError",
    "ReleaseExistsError",
    "ReleaseNotFoundError",
    "ReportFigureParser",
    "RunContext",
    "SourceCatalog",
    "SourceConnector",
    "SourceSchemaError",
    "StagedRelease",
    "SystemClock",
    "TableRef",
    "TableStore",
    "ValidationIssue",
    "ValidationReport",
    "Validator",
]
