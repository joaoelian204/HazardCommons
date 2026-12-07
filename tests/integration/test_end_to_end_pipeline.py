"""Pipeline completo con plugins reales (fs, polars, pandera, duckdb, usgs) y HTTP falso: ingest -> process -> build -> query."""

from pathlib import Path

import pytest

from hazardcommons_connector_usgs import plugin as usgs_plugin
from hazardcommons_core.application import BuildRelease, IngestSource, ProcessSource
from hazardcommons_core.config import InMemorySourceCatalog
from hazardcommons_core.kernel import PLUGIN_API_VERSION, Kernel, PluginContext
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, Publisher, ReleaseExistsError, SourceCatalog
from hazardcommons_query_duckdb import DuckDBQueryEngine
from hazardcommons_storage_filesystem import plugin as filesystem_plugin
from hazardcommons_tables_polars import plugin as tables_plugin
from hazardcommons_validation_pandera import plugin as validation_plugin
from tests.conftest import FIXTURES, TEST_RUN, FakeHttp, FixedClock, make_source


class OfflineDoubles:
    name = "offline-doubles"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        fixture = (FIXTURES / "usgs" / "events.geojson").read_bytes()
        source = make_source(source_id="usgs-earthquakes")
        ctx.bind(HttpClient, lambda: FakeHttp(fixture))
        ctx.bind(Clock, FixedClock, replace=True)
        ctx.bind(SourceCatalog, lambda: InMemorySourceCatalog([source]))


@pytest.fixture
def kernel(tmp_path: Path) -> Kernel:
    kernel = Kernel()
    settings = {"root": str(tmp_path)}
    kernel.install(filesystem_plugin, settings=settings)
    kernel.install(tables_plugin, settings=settings)
    kernel.install(validation_plugin, settings={"strict": True})
    kernel.install(usgs_plugin, settings={"window_days": 7})
    kernel.install(OfflineDoubles())
    return kernel


def test_full_pipeline_publishes_traceable_release(kernel: Kernel, tmp_path: Path) -> None:
    IngestSource(kernel.registry).run("usgs-earthquakes", FetchRequest())
    processed = ProcessSource(kernel.registry, TEST_RUN).run("usgs-earthquakes")
    manifest = BuildRelease(kernel.registry, TEST_RUN).run("v0.1.0-test")

    assert processed.tables["physical-events"].row_count == 3
    datasets = {entry.dataset_id: entry for entry in manifest.datasets}
    assert set(datasets) == {"physical-events", "transformations"}
    dataset = datasets["physical-events"]
    assert dataset.row_count == 3
    assert dataset.source_ids == ("usgs-earthquakes",)
    assert (tmp_path / "gold" / "latest" / "DATA_DICTIONARY.md").exists()
    assert kernel.registry.resolve(Publisher).latest_manifest() == manifest

    engine = DuckDBQueryEngine(
        database=":memory:", read_only=True, views={"events": f"{tmp_path}/gold/latest/physical-events/*.parquet"}
    )
    rows = engine.query("SELECT source_record_id, primary_metric_status FROM events WHERE primary_metric_value IS NULL")
    assert rows == [{"source_record_id": "test0002", "primary_metric_status": "unknown"}]


def test_reingesting_keeps_one_row_per_source_record(kernel: Kernel) -> None:
    ingest = IngestSource(kernel.registry)
    ingest.run("usgs-earthquakes", FetchRequest())
    kernel.registry.bind(Clock, lambda: FixedClock(FixedClock().now().replace(hour=1)), provider="test", replace=True)
    ingest.run("usgs-earthquakes", FetchRequest())
    assert ProcessSource(kernel.registry, TEST_RUN).run("usgs-earthquakes").rows_written == 3


def test_releases_are_immutable(kernel: Kernel) -> None:
    IngestSource(kernel.registry).run("usgs-earthquakes", FetchRequest())
    ProcessSource(kernel.registry, TEST_RUN).run("usgs-earthquakes")
    BuildRelease(kernel.registry, TEST_RUN).run("v1")
    with pytest.raises(ReleaseExistsError):
        BuildRelease(kernel.registry, TEST_RUN).run("v1")
