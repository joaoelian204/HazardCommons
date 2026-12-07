"""Lectura de documentos oficiales: texto por página (tecnología intercambiable) y reglas de cifras propias de cada fuente."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol, runtime_checkable


class DocumentExtractionError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class ParsedFigure:
    indicator: str
    indicator_label: str
    value: Decimal
    unit: str
    is_estimate: bool
    page_number: int
    evidence: str
    source_note: str | None = None
    territory: str | None = None
    territorial_scope: str | None = None


@runtime_checkable
class DocumentTextExtractor(Protocol):
    def extract_pages(self, content: bytes) -> list[str]:
        """Texto de cada página, en orden. Lanza DocumentExtractionError si el documento no se puede leer."""
        ...


@runtime_checkable
class ReportFigureParser(Protocol):
    def parse(self, pages: list[str]) -> list[ParsedFigure]:
        """Cifras explícitamente reconocidas en el documento; lo ambiguo no se devuelve ni se adivina."""
        ...
