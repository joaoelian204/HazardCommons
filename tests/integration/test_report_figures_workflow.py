"""Índice SNGR -> PDF -> cifras -> idempotencia -> revisión humana -> release, sin red (extractor de texto falso)."""

import json
from datetime import timedelta
from pathlib import Path

import pytest

from hazardcommons_connector_sngr import plugin as sngr_plugin
from hazardcommons_core.application import (
    BuildRelease,
    DocumentSelection,
    ExtractReportFigures,
    IngestSource,
    InvalidReviewError,
    ProcessSource,
    ReviewFigure,
)
from hazardcommons_core.config import InMemorySourceCatalog
from hazardcommons_core.domain import MatchDecision
from hazardcommons_core.kernel import PLUGIN_API_VERSION, Kernel, PluginContext
from hazardcommons_core.ports import (
    Clock,
    DocumentExtractionError,
    DocumentTextExtractor,
    FetchRequest,
    HttpClient,
    HttpResponse,
    SourceCatalog,
    TableStore,
)
from hazardcommons_storage_filesystem import plugin as filesystem_plugin
from hazardcommons_tables_polars import plugin as tables_plugin
from hazardcommons_validation_pandera import plugin as validation_plugin
from tests.conftest import FIXED_NOW, FIXTURES, TEST_RUN, FixedClock, make_source

TEXT_BY_DOCUMENT = {
    "Informe-No-01-Canton-San-Vicente.pdf": [
        """Fallecidos: 3*   Personas afectadas (estimaciones): 9.302*
* Cifras preliminares.
Detalle de afectaciones por cantón
Nro. Cantón
Nro. de Eventos
Personas Impactadas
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
1 SAN VICENTE 1 10 4 6 2 1 3 0 0 0 0 0 0 0"""
    ],
    "Sitrep-Nacional-No-129.pdf": ["Personas Fallecidas: 46\nViviendas Afectadas: 51.064"],
}


class DocumentHttp:
    def get(self, url, *, params=None, headers=None) -> HttpResponse:  # type: ignore[no-untyped-def]
        if url.endswith(".pdf"):
            return HttpResponse(url=url, status=200, content=b"%PDF-" + url.encode(), media_type="application/pdf")
        return HttpResponse(url=url, status=200, content=(FIXTURES / "sngr" / "posts.json").read_bytes())


class FixtureTextExtractor:
    def extract_pages(self, content: bytes) -> list[str]:
        document_name = content.decode().rsplit("/", 1)[-1]
        if document_name not in TEXT_BY_DOCUMENT:
            raise DocumentExtractionError("sin capa de texto")
        return TEXT_BY_DOCUMENT[document_name]


class OfflineDoubles:
    name = "offline-doubles"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        sources = [
            make_source(source_id="sngr-situation-reports", access_url="https://sngr.test/wp-json/wp/v2/posts"),
            make_source(source_id="sngr-report-documents"),
        ]
        ctx.bind(HttpClient, DocumentHttp)
        ctx.bind(DocumentTextExtractor, FixtureTextExtractor)
        ctx.bind(Clock, FixedClock, replace=True)
        ctx.bind(SourceCatalog, lambda: InMemorySourceCatalog(sources))


@pytest.fixture
def kernel(tmp_path: Path) -> Kernel:
    kernel = Kernel()
    kernel.install(filesystem_plugin, settings={"root": str(tmp_path)})
    kernel.install(tables_plugin, settings={"root": str(tmp_path)})
    kernel.install(validation_plugin, settings={"strict": True})
    kernel.install(sngr_plugin)
    kernel.install(OfflineDoubles())
    IngestSource(kernel.registry).run("sngr-situation-reports", FetchRequest())
    ProcessSource(kernel.registry, TEST_RUN).run("sngr-situation-reports")
    return kernel


def _extract(kernel: Kernel, **selection: object) -> object:
    return ExtractReportFigures(kernel.registry, TEST_RUN, documents_source_id="sngr-report-documents").run(
        DocumentSelection(**selection)  # type: ignore[arg-type]
    )


def _figures(kernel: Kernel) -> dict[tuple[str, str], dict]:
    tables = kernel.registry.resolve(TableStore)
    return {
        (row["territory"] or "", row["indicator"]): row
        for part in tables.list("silver/reported-figures")
        for row in tables.read(part)
    }


def test_figures_are_extracted_once_per_document_with_report_context(kernel: Kernel) -> None:
    result = _extract(kernel)
    figures = _figures(kernel)

    tables = kernel.registry.resolve(TableStore)
    rows = [row for part in tables.list("silver/reported-figures") for row in tables.read(part)]
    assert len({row["figure_id"] for row in rows}) == len(rows)
    san_vicente = figures[("San Vicente-Manabi", "personas_afectadas")]
    assert (san_vicente["value"], san_vicente["value_status"], san_vicente["province"]) == (
        9302.0,
        "estimated_by_source",
        "Manabí",
    )
    assert san_vicente["source_note"] == "Cifras preliminares."
    canton_impact = figures[("SAN VICENTE", "personas_impactadas")]
    assert (canton_impact["value"], canton_impact["territorial_scope"], canton_impact["province"]) == (
        10.0,
        "local",
        "Manabí",
    )
    assert figures[("Nacional", "viviendas_afectadas")]["value"] == 51064.0
    assert result.figures_written == 18
    assert len(result.failures) == 3, "los PDF sin texto se informan y no detienen la extracción"

    an_hour_later = FixedClock(FIXED_NOW + timedelta(hours=1))
    kernel.registry.bind(Clock, lambda: an_hour_later, provider="test-clock", replace=True)
    again = _extract(kernel)
    assert (again.documents_skipped, again.figures_written) == (2, 0)


def test_selection_filters_by_province(kernel: Kernel) -> None:
    _extract(kernel, province="manabi")
    assert {territory for territory, _ in _figures(kernel)} == {"San Vicente-Manabi", "SAN VICENTE"}


def test_human_review_of_figures_is_recorded_and_published(kernel: Kernel) -> None:
    _extract(kernel)
    figure_id = _figures(kernel)[("San Vicente-Manabi", "fallecidos")]["figure_id"]
    ReviewFigure(kernel.registry).run(
        figure_id, MatchDecision.CONFIRMED, "analista", "Coincide con la página 1 del PDF"
    )
    with pytest.raises(InvalidReviewError):
        ReviewFigure(kernel.registry).run("no-existe", MatchDecision.CONFIRMED, "analista", "motivo")

    manifest = BuildRelease(kernel.registry, TEST_RUN).run("cifras")
    published = {entry.dataset_id: entry.row_count for entry in manifest.datasets}
    assert (published["reported-figures"], published["figure-reviews"]) == (18, 1)
    assert json.loads(json.dumps(published))["situation-reports"] == 6
