"""Registro de fuentes y reglas de onboarding."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum


class SourceStatus(StrEnum):
    CANDIDATE = "candidate"
    UNDER_REVIEW = "under_review"
    ACTIVE = "active"
    DEGRADED = "degraded"
    PAUSED = "paused"
    RETIRED = "retired"


class AccessMethod(StrEnum):
    API = "api"
    BULK_FILE = "bulk_file"
    PORTAL_DOWNLOAD = "portal_download"
    REPORT = "report"
    MANUAL = "manual"


class Permission(StrEnum):
    """Lo que los términos de la fuente permiten. ``unknown`` se trata como prohibido."""

    ALLOWED = "allowed"
    METADATA_ONLY = "metadata_only"
    PROHIBITED = "prohibited"
    UNKNOWN = "unknown"


INGESTIBLE_STATUSES = frozenset({SourceStatus.ACTIVE, SourceStatus.DEGRADED})


@dataclass(frozen=True, slots=True)
class Source:
    source_id: str
    institution_name: str
    dataset_name: str
    official_landing_url: str
    access_method: AccessMethod
    status: SourceStatus = SourceStatus.CANDIDATE
    access_url: str | None = None
    format: str | None = None
    license_id: str | None = None
    terms_url: str | None = None
    attribution_text: str | None = None
    coverage_start: date | None = None
    coverage_end: date | None = None
    documented_update_frequency: str | None = None
    raw_retention: Permission = Permission.UNKNOWN
    redistribution: Permission = Permission.UNKNOWN
    known_limitations: tuple[str, ...] = field(default_factory=tuple)

    @property
    def may_store_raw(self) -> bool:
        return self.raw_retention is Permission.ALLOWED

    @property
    def may_redistribute(self) -> bool:
        return self.redistribution is Permission.ALLOWED

    def activation_blockers(self) -> list[str]:
        """Requisitos del checklist de onboarding que faltan para marcarla ``active``.

        Ver docs/fuentes/onboarding.md. Una URL existente no basta.
        """
        blockers: list[str] = []
        if not self.access_url:
            blockers.append("falta access_url (endpoint o URL de descarga)")
        if not self.format:
            blockers.append("falta format")
        if not (self.license_id or self.terms_url):
            blockers.append("faltan licencia o términos de uso (license_id / terms_url)")
        if not self.attribution_text:
            blockers.append("falta attribution_text")
        if self.raw_retention is Permission.UNKNOWN:
            blockers.append("raw_retention sin evaluar")
        if self.redistribution is Permission.UNKNOWN:
            blockers.append("redistribution sin evaluar")
        return blockers
