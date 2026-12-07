"""Cifras publicadas dentro de documentos oficiales (p. ej. personas afectadas en un informe de situación).

Cada cifra conserva la etiqueta original, la página y un fragmento de evidencia. Se guarda en formato largo (una fila
por indicador) para no forzar equivalencias entre conceptos de distintas fuentes ("damnificado" no es "desplazado").
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from hazardcommons_core.domain.values import Measured


@dataclass(frozen=True, slots=True)
class ReportedFigure:
    figure_id: str
    document_id: str
    indicator: str
    indicator_label: str
    measurement: Measured[Decimal]
    page_number: int
    evidence: str
    territory: str | None = None
    province: str | None = None
    territorial_scope: str | None = None
    period_start: date | None = None
    period_end: date | None = None
    source_note: str | None = None
