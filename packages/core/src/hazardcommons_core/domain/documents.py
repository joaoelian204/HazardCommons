"""Documentos oficiales publicados por una fuente (informes de situación, infografías): se indexan, no se reinterpretan.

Las inconsistencias detectadas en la propia fuente se conservan como `quality_flags`; nunca se corrigen en silencio.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum


class DocumentQualityFlag(StrEnum):
    SHARED_DOCUMENT = "documento_compartido_por_varios_informes"
    NUMBER_MISMATCH = "numero_del_titulo_no_coincide_con_el_archivo"
    TERRITORY_MISMATCH = "territorio_del_titulo_no_aparece_en_el_archivo"
    PERIOD_NOT_PARSED = "periodo_no_identificado_en_el_titulo"


@dataclass(frozen=True, slots=True)
class SituationReport:
    document_id: str
    title: str
    document_url: str
    document_format: str
    published_at: datetime
    territory: str | None = None
    province: str | None = None
    territorial_scope: str | None = None
    report_number: int | None = None
    period_start: date | None = None
    period_end: date | None = None
    collection_title: str | None = None
    collection_url: str | None = None
    modified_at: datetime | None = None
    quality_flags: tuple[DocumentQualityFlag, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.period_start and self.period_end and self.period_end < self.period_start:
            object.__setattr__(self, "quality_flags", (*self.quality_flags, DocumentQualityFlag.PERIOD_NOT_PARSED))
            object.__setattr__(self, "period_start", None)
            object.__setattr__(self, "period_end", None)
