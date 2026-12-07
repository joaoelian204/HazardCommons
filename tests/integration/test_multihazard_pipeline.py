"""Multiamenaza sin red: ONI + lluvia + GDACS -> silver (eventos y series) -> fases ENSO -> release y citas."""

from pathlib import Path

import pytest

from hazardcommons_connector_gdacs import plugin as gdacs_plugin
from hazardcommons_connector_noaa_cpc import plugin as noaa_plugin
from hazardcommons_connector_open_meteo import plugin as open_meteo_plugin
from hazardcommons_core.application import BuildRelease, CiteRelease, ClassifyEnsoPhases, IngestSource, ProcessSource
from hazardcommons_core.config import InMemorySourceCatalog
from hazardcommons_core.kernel import PLUGIN_API_VERSION, Kernel, PluginContext
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, HttpResponse, SourceCatalog, TableStore
from hazardcommons_storage_filesystem import plugin as filesystem_plugin
from hazardcommons_tables_polars import plugin as tables_plugin
from hazardcommons_validation_pandera import plugin as validation_plugin
from tests.conftest import FIXTURES, TEST_RUN, FixedClock, make_source

FIXTURE_BY_HOST = {
    "noaa.test": "noaa/oni.txt",
    "archive.test": "open_meteo/precipitation_guayaquil.json",
    "gdacs.test": "gdacs/ecuador.geojson",
}
SOURCE_HOSTS = {"noaa-cpc-oni": "noaa.test", "open-meteo-precipitation": "archive.test", "gdacs-events": "gdacs.test"}


class FixtureHttp:
    def get(self, url, *, params=None, headers=None) -> HttpResponse:  # type: ignore[no-untyped-def]
        host = url.split("/")[2]
        query = "&".join(f"{key}={value}" for key, value in (params or {}).items())
        return HttpResponse(url=f"{url}?{query}", status=200, content=(FIXTURES / FIXTURE_BY_HOST[host]).read_bytes())


class OfflineDoubles:
    name = "offline-doubles"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        sources = [
            make_source(source_id=source_id, access_url=f"https://{host}/api")
            for source_id, host in SOURCE_HOSTS.items()
        ]
        ctx.bind(HttpClient, FixtureHttp)
        ctx.bind(Clock, FixedClock, replace=True)
        ctx.bind(SourceCatalog, lambda: InMemorySourceCatalog(sources))


@pytest.fixture
def kernel(tmp_path: Path) -> Kernel:
    kernel = Kernel()
    kernel.install(filesystem_plugin, settings={"root": str(tmp_path)})
    kernel.install(tables_plugin, settings={"root": str(tmp_path)})
    kernel.install(validation_plugin, settings={"strict": True})
    kernel.install(noaa_plugin)
    kernel.install(gdacs_plugin, settings={"country": "Ecuador"})
    kernel.install(
        open_meteo_plugin,
        settings={
            "variables": {"open-meteo-precipitation": "precipitation_sum"},
            "locations": [{"id": "guayaquil", "name": "Guayaquil", "latitude": -2.1894, "longitude": -79.8891}],
        },
    )
    kernel.install(OfflineDoubles())
    return kernel


def test_multihazard_release_separates_events_series_and_derived_phases(kernel: Kernel) -> None:
    processed = {}
    for source_id in SOURCE_HOSTS:
        IngestSource(kernel.registry).run(source_id, FetchRequest())
        processed[source_id] = ProcessSource(kernel.registry, TEST_RUN).run(source_id)

    assert set(processed["noaa-cpc-oni"].tables) == {"series-observations"}
    assert set(processed["gdacs-events"].tables) == {"physical-events"}
    assert processed["open-meteo-precipitation"].tables["series-observations"].row_count == 3

    enso = ClassifyEnsoPhases(kernel.registry, TEST_RUN, {"series_id": "noaa-cpc-oni"}).run()
    assert (enso.latest["season_id"], enso.latest["phase"], enso.latest["is_provisional"]) == (
        "JAS 2026",
        "el_nino",
        "false",
    )
    assert enso.latest["strength"] == "very_strong"
    tables = kernel.registry.resolve(TableStore)
    three_cold_seasons = [row["phase"] for row in tables.read(enso.table)][:3]
    assert three_cold_seasons == ["neutral", "neutral", "neutral"], "3 trimestres fríos no alcanzan los 5 de NOAA"

    manifest = BuildRelease(kernel.registry, TEST_RUN).run("multihazard")
    published = {entry.dataset_id: entry.row_count for entry in manifest.datasets}
    assert published["series-observations"] == 13
    assert published["enso-phases"] == 10
    assert published["physical-events"] == 2

    cited = {citation.key for citation in CiteRelease(kernel.registry).run("multihazard")}
    assert cited == {"hazardcommons_multihazard", *SOURCE_HOSTS}
