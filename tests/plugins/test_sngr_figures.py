"""Parser de cifras de la SNGR y extractor pypdf, con texto sintético que reproduce los formatos reales."""

import io
from decimal import Decimal

import pytest
from pypdf import PdfWriter

from hazardcommons_connector_sngr import SngrFigureParser, parse_spanish_number
from hazardcommons_core.ports import DocumentExtractionError
from hazardcommons_extraction_pypdf import PypdfTextExtractor

NATIONAL_PAGE = """Afectación a Personas
 Personas Fallecidas: 46
 Personas Heridas: 26
 Personas Afectadas: 105.089 *
 Viviendas Destruidas: 204
 Km Vías Afectadas: 63,82
 Hectáreas Perdidas: 18.704,00
* Estas cifras fueron ajustadas, pasando de estimaciones iniciales a cifras finales de evaluación."""
CANTON_PAGE = """se registraron un total de 248 eventos adversos afectando a 22 cantones
Fallecidos: 3*   Personas afectadas (estimaciones): 9.302*
-172 personas afectadas directamente"""
CANTON_TABLE_PAGE = """5. Detalle de afectaciones por cantón
Nro. Cantón
Nro. de Eventos
P ersonas Impactadas
Personas Afectadas
Personas Damnificadas
Familias Afectadas
Familias Damnificadas
Viviendas Afectadas
Viviendas Destruidas
Bienes Públicos Afectados
Bienes Públicos Destruidos
UE Afectadas con daño estructural
UE Afectación Funcional
Ha. Cultivos Afectados
Km Vías Afectadas
1 TOSAGUA 1 905 402 503 182 205 228 10 0 0 0 0 0 0
3 PICHINCHA 5 3 3
2 24 DE MAYO 4 5 0 5 0 2 0 2 0 0 0 0 2 0,11
Total general 5 910 402 508 182 207 228 12 0 0 0 0 2 0,11
Personas impactadas incluye personas afectadas y damnificadas."""


def _by_indicator(*pages: str) -> dict:
    return {figure.indicator: figure for figure in SngrFigureParser().parse(list(pages))}


@pytest.mark.parametrize(
    ("text", "expected"),
    [("105.089", "105089"), ("29,16", "29.16"), ("12.022,00", "12022.00"), ("4656", "4656"), ("0.4", "0.4")],
)
def test_spanish_number_format(text: str, expected: str) -> None:
    assert parse_spanish_number(text) == Decimal(expected)


def test_summary_figures_keep_label_page_and_evidence() -> None:
    figures = _by_indicator("Portada sin cifras", NATIONAL_PAGE)
    deaths = figures["fallecidos"]
    assert (deaths.value, deaths.unit, deaths.page_number, deaths.is_estimate) == (Decimal(46), "personas", 2, False)
    assert "Personas Fallecidas: 46" in deaths.evidence
    assert figures["vias_afectadas_km"].value == Decimal("63.82")
    assert figures["hectareas_perdidas"].value == Decimal("18704.00")


def test_asterisk_marks_estimate_with_the_documents_own_note() -> None:
    affected = _by_indicator(NATIONAL_PAGE)["personas_afectadas"]
    assert affected.is_estimate
    assert affected.source_note is not None and affected.source_note.startswith("Estas cifras fueron ajustadas")


def test_estimate_label_and_sentences_are_recognised_but_narrative_is_not() -> None:
    figures = _by_indicator(CANTON_PAGE)
    assert figures["personas_afectadas"].value == Decimal(9302)
    assert figures["personas_afectadas"].is_estimate
    assert (figures["eventos_adversos"].value, figures["cantones_afectados"].value) == (Decimal(248), Decimal(22))


def test_unknown_labels_are_not_guessed() -> None:
    assert _by_indicator("Personas evacuadas: 12\nAlbergues activos: 3") == {}


def test_canton_table_rows_preserve_each_measurement_and_skip_total() -> None:
    figures = SngrFigureParser().parse([CANTON_TABLE_PAGE])
    by_territory_and_indicator = {(figure.territory, figure.indicator): figure for figure in figures}

    assert len(figures) == 28
    impact = by_territory_and_indicator[("TOSAGUA", "personas_impactadas")]
    assert (impact.value, impact.unit, impact.page_number, impact.territorial_scope) == (
        Decimal(905),
        "personas",
        1,
        "local",
    )
    assert "1 TOSAGUA 1 905 402 503" in impact.evidence
    assert impact.source_note == "Personas impactadas incluye personas afectadas y damnificadas."
    roads = by_territory_and_indicator[("24 DE MAYO", "vias_afectadas_km")]
    assert roads.value == Decimal("0.11")
    assert by_territory_and_indicator[("24 DE MAYO", "personas_afectadas")].value == Decimal(0)
    assert "P ersonas Impactadas" in impact.evidence
    assert ("TOTAL GENERAL", "personas_impactadas") not in by_territory_and_indicator


def test_canton_rows_without_the_expected_section_and_header_are_ignored() -> None:
    row = "1 TOSAGUA 1 905 402 503 182 205 228 10 0 0 0 0 0 0"
    assert SngrFigureParser().parse([row]) == []
    assert SngrFigureParser().parse([CANTON_TABLE_PAGE.replace("UE Afectación Funcional", "Otra columna")]) == []


def test_pypdf_rejects_non_pdf_and_pdf_without_text_layer() -> None:
    extractor = PypdfTextExtractor(max_pages=10)
    with pytest.raises(DocumentExtractionError):
        extractor.extract_pages(b"<html>no es un pdf</html>")
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    scanned_like = io.BytesIO()
    writer.write(scanned_like)
    with pytest.raises(DocumentExtractionError, match="OCR"):
        extractor.extract_pages(scanned_like.getvalue())
