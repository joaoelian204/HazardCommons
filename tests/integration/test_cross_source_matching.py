"""Fase 2 sin red: USGS + FDSN -> silver -> candidatos de emparejamiento -> release con trazabilidad completa."""

import json
from pathlib import Path

import pytest

from hazardcommons_connector_fdsn import plugin as fdsn_plugin
from hazardcommons_connector_usgs import plugin as usgs_plugin
from hazardcommons_core.application import BuildRelease, IngestSource, MatchEvents, NothingToProcessError, ProcessSource
from hazardcommons_core.config import InMemorySourceCatalog
from hazardcommons_core.kernel import PLUGIN_API_VERSION, Kernel, PluginContext
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, HttpResponse, SourceCatalog, TableStore
from hazardcommons_matching_spatiotemporal import plugin as matching_plugin
from hazardcommons_storage_filesystem import plugin as filesystem_plugin
from hazardcommons_tables_polars import plugin as tables_plugin
from hazardcommons_validation_pandera import plugin as validation_plugin
from tests.conftest import FIXTURES, TEST_RUN, FixedClock, make_source

THRESHOLDS = {"max_time_delta_seconds": 60, "max_distance_km": 100, "probable_min_score": 0.7}


class FixtureHttpByHost:
    def get(self, url, *, params=None, headers=None) -> HttpResponse:  # type: ignore[no-untyped-def]
        fixture = "fdsn/events.txt" if "fdsn" in url else "usgs/events.geojson"
        return HttpResponse(url=url, status=200, content=(FIXTURES / fixture).read_bytes())


class OfflineDoubles:
    name = "offline-doubles"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        sources = [
            make_source(source_id="usgs-earthquakes", access_url="https://usgs.test/query"),
            make_source(source_id="emsc-earthquakes", access_url="https://emsc.test/fdsnws/event/1/query"),
        ]
        ctx.bind(HttpClient, FixtureHttpByHost)
        ctx.bind(Clock, FixedClock, replace=True)
        ctx.bind(SourceCatalog, lambda: InMemorySourceCatalog(sources))


@pytest.fixture
def kernel(tmp_path: Path) -> Kernel:
    kernel = Kernel()
    kernel.install(filesystem_plugin, settings={"root": str(tmp_path)})
    kernel.install(tables_plugin, settings={"root": str(tmp_path)})
    kernel.install(validation_plugin, settings={"strict": True})
    kernel.install(usgs_plugin)
    kernel.install(fdsn_plugin, settings={"sources": ["emsc-earthquakes"]})
    kernel.install(matching_plugin)
    kernel.install(OfflineDoubles())
    return kernel


def _ingest_and_process(kernel: Kernel, *source_ids: str) -> None:
    for source_id in source_ids:
        IngestSource(kernel.registry).run(source_id, FetchRequest())
        ProcessSource(kernel.registry, TEST_RUN).run(source_id)


def test_matching_needs_two_sources(kernel: Kernel) -> None:
    _ingest_and_process(kernel, "usgs-earthquakes")
    with pytest.raises(NothingToProcessError):
        MatchEvents(kernel.registry, TEST_RUN, THRESHOLDS).run()


def test_cross_source_candidates_are_traceable_and_published(kernel: Kernel) -> None:
    _ingest_and_process(kernel, "usgs-earthquakes", "emsc-earthquakes")
    result = MatchEvents(kernel.registry, TEST_RUN, THRESHOLDS).run()

    tables = kernel.registry.resolve(TableStore)
    candidates = {(row["event_a_id"], row["event_b_id"]): row for row in tables.read(result.table)}
    assert set(candidates) == {
        ("emsc-earthquakes:synth_e1", "usgs:test0001"),
        ("emsc-earthquakes:synth_e2", "usgs:test0002"),
    }
    assert {row["decision"] for row in candidates.values()} == {"probable"}
    assert json.loads(next(iter(candidates.values()))["thresholds"]) == THRESHOLDS

    transformations = [row for part in tables.list("silver/transformations") for row in tables.read(part)]
    operations = sorted(row["operation_name"] for row in transformations)
    assert operations == ["match_events", "process_source", "process_source"]
    match_lineage = next(row for row in transformations if row["operation_name"] == "match_events")
    assert json.loads(match_lineage["output_fingerprints"]) == [result.table.sha256]

    manifest = BuildRelease(kernel.registry, TEST_RUN).run("pilot-test")
    published = {entry.dataset_id: entry for entry in manifest.datasets}
    assert {dataset_id: entry.row_count for dataset_id, entry in published.items()} == {
        "physical-events": 6,
        "event-match-candidates": 2,
        "transformations": 3,
    }
    assert published["event-match-candidates"].source_ids == ("emsc-earthquakes", "usgs-earthquakes")
