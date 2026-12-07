"""Cifras del resumen de los informes de situación de la SNGR ("Etiqueta: valor"), con vocabulario controlado.

Reglas:
- Se toma la primera aparición de cada indicador en forma "Etiqueta: valor" (el resumen precede al detalle por evento;
  las frases narrativas como "-172 personas afectadas directamente" no tienen dos puntos y no se confunden).
- Números en formato español: el punto separa miles y la coma decimales ("105.089" = 105089; "29,16" = 29.16).
- Una cifra es estimación de la fuente si la etiqueta dice "(estimaciones)" o lleva asterisco; la nota del asterisco
  del propio documento se conserva.
- Lo que no coincide con el vocabulario no se devuelve.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal

from hazardcommons_core.ports import ParsedFigure


@dataclass(frozen=True, slots=True)
class Indicator:
    code: str
    unit: str
    label_pattern: str


INDICATORS = (
    Indicator("fallecidos", "personas", r"(?:personas\s+)?fallecid[oa]s"),
    Indicator("heridos", "personas", r"(?:personas\s+)?herid[oa]s"),
    Indicator("desaparecidos", "personas", r"(?:personas\s+)?desaparecid[oa]s"),
    Indicator("personas_afectadas", "personas", r"personas\s+afectadas"),
    Indicator("personas_damnificadas", "personas", r"personas\s+damnificadas"),
    Indicator("familias_afectadas", "familias", r"familias\s+afectadas"),
    Indicator("familias_damnificadas", "familias", r"familias\s+damnificadas"),
    Indicator("viviendas_afectadas", "viviendas", r"viviendas\s+afectadas"),
    Indicator("viviendas_destruidas", "viviendas", r"viviendas\s+destruidas"),
    Indicator("puentes_afectados", "puentes", r"puentes\s+afectados"),
    Indicator("puentes_destruidos", "puentes", r"puentes\s+destruidos"),
    Indicator("vias_afectadas_km", "km", r"km\s+v[ií]as\s+afectadas"),
    Indicator("bienes_publicos_afectados", "bienes", r"bienes\s+p[uú]blicos\s+afectados"),
    Indicator("bienes_publicos_destruidos", "bienes", r"bienes\s+p[uú]blicos\s+destruidos"),
    Indicator("bienes_privados_afectados", "bienes", r"bienes\s+privados\s+afectados"),
    Indicator("bienes_privados_destruidos", "bienes", r"bienes\s+privados\s+destruidos"),
    Indicator("centros_educativos_afectados", "establecimientos", r"centros\s+educativos\s+afectados"),
    Indicator("centros_salud_afectados", "establecimientos", r"centros\s+(?:de\s+)?salud\s+afectados"),
    Indicator("hectareas_afectadas", "ha", r"hect[aá]reas\s+afectadas"),
    Indicator("hectareas_perdidas", "ha", r"hect[aá]reas\s+perdidas"),
    Indicator("animales_afectados", "animales", r"animales\s+afectados"),
    Indicator("animales_muertos", "animales", r"animales\s+muertos"),
)
NUMBER = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?"
LABEL_VALUE = r"(?<![\w-])(?P<label>{label})\s*(?P<estimate>\(estimaci[oó]n(?:es)?\))?\s*:\s*(?P<value>{number})\s*(?P<asterisk>\*)?"
SENTENCE_FIGURES = (
    Indicator("eventos_adversos", "eventos", r"(?:total\s+de|registrado)\s+(?P<value>\d[\d.]*)\s+eventos\s+adversos"),
    Indicator("cantones_afectados", "cantones", r"afectando\s+a\s+(?P<value>\d+)\s+cantones"),
)
ASTERISK_NOTE = re.compile(r"^\s*\*\s*(?P<note>[^\n]{10,300})", re.MULTILINE)
EVIDENCE_MARGIN = 50
ESTIMATE_NOTE = "La fuente presenta la cifra como estimación."


def parse_spanish_number(text: str) -> Decimal:
    if "," in text:
        return Decimal(text.replace(".", "").replace(",", "."))
    groups = text.split(".")
    if len(groups) > 1 and all(len(group) == 3 for group in groups[1:]):
        return Decimal("".join(groups))
    return Decimal(text)


def _evidence(page: str, start: int, end: int) -> str:
    return re.sub(r"\s+", " ", page[max(0, start - EVIDENCE_MARGIN) : end + EVIDENCE_MARGIN]).strip()


def _asterisk_note(pages: list[str]) -> str | None:
    for page in pages:
        if match := ASTERISK_NOTE.search(page):
            return re.sub(r"\s+", " ", match["note"]).strip()
    return None


class SngrFigureParser:
    def parse(self, pages: list[str]) -> list[ParsedFigure]:
        asterisk_note = _asterisk_note(pages)
        figures = [figure for indicator in INDICATORS if (figure := self._labelled(pages, indicator, asterisk_note))]
        figures += [figure for indicator in SENTENCE_FIGURES if (figure := self._sentence(pages, indicator))]
        return figures

    @staticmethod
    def _labelled(pages: list[str], indicator: Indicator, asterisk_note: str | None) -> ParsedFigure | None:
        pattern = re.compile(LABEL_VALUE.format(label=indicator.label_pattern, number=NUMBER), re.IGNORECASE)
        for page_number, page in enumerate(pages, start=1):
            if match := pattern.search(page):
                has_asterisk = bool(match["asterisk"])
                is_estimate = bool(match["estimate"]) or has_asterisk
                note = (asterisk_note if has_asterisk else None) or (ESTIMATE_NOTE if match["estimate"] else None)
                return ParsedFigure(
                    indicator=indicator.code,
                    indicator_label=re.sub(r"\s+", " ", match["label"]).strip(),
                    value=parse_spanish_number(match["value"]),
                    unit=indicator.unit,
                    is_estimate=is_estimate,
                    page_number=page_number,
                    evidence=_evidence(page, match.start(), match.end()),
                    source_note=note,
                )
        return None

    @staticmethod
    def _sentence(pages: list[str], indicator: Indicator) -> ParsedFigure | None:
        pattern = re.compile(indicator.label_pattern, re.IGNORECASE)
        for page_number, page in enumerate(pages, start=1):
            if match := pattern.search(page):
                return ParsedFigure(
                    indicator=indicator.code,
                    indicator_label=re.sub(r"\s+", " ", match.group(0)).strip(),
                    value=parse_spanish_number(match["value"]),
                    unit=indicator.unit,
                    is_estimate=False,
                    page_number=page_number,
                    evidence=_evidence(page, match.start(), match.end()),
                )
        return None
