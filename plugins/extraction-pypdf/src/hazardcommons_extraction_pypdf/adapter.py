"""Extracción de texto de PDF con pypdf. Solo lee texto incrustado: un PDF escaneado sin capa de texto devuelve páginas vacías."""

from __future__ import annotations

import io

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from hazardcommons_core.ports import DocumentExtractionError

PDF_SIGNATURE = b"%PDF"


class PypdfTextExtractor:
    def __init__(self, *, max_pages: int) -> None:
        self._max_pages = max_pages

    def extract_pages(self, content: bytes) -> list[str]:
        if not content.lstrip().startswith(PDF_SIGNATURE):
            raise DocumentExtractionError("El contenido no es un PDF (firma %PDF ausente).")
        try:
            reader = PdfReader(io.BytesIO(content))
            if len(reader.pages) > self._max_pages:
                raise DocumentExtractionError(
                    f"El PDF tiene {len(reader.pages)} páginas; el límite es {self._max_pages}."
                )
            pages = [page.extract_text() or "" for page in reader.pages]
        except PdfReadError as error:
            raise DocumentExtractionError(f"PDF ilegible: {error}") from error
        if not any(page.strip() for page in pages):
            raise DocumentExtractionError("El PDF no tiene capa de texto (posible documento escaneado; requiere OCR).")
        return pages
