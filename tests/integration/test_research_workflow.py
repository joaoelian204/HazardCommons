"""Fase 3 sin red: corrección publicada por la fuente -> historial de cambios -> dos releases -> diff, citas y revisión humana."""

import json
from datetime import timedelta
from pathlib import Path

import pytest

from hazardcommons_connector_fdsn import plugin as fdsn_plugin
from hazardcommons_connector_usgs import plugin as usgs_plugin
from hazardcommons_core.application import (
    BuildRelease,
    CiteRelease,
    CompareReleases,
    IngestSource,
    InvalidReviewError,
    MatchEvents,
    ProcessSource,
    ReviewMatch,
    TrackSourceChanges,
)
from hazardcommons_core.config import InMemorySourceCatalog
from hazardcommons_core.domain import MatchDecision
from hazardcommons_core.kernel import PLUGIN_API_VERSION, Kernel, PluginContext
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, HttpResponse, SourceCatalog, TableStore
from hazardcommons_matching_spatiotemporal import plugin as matching_plugin
from hazardcommons_storage_filesystem import plugin as filesystem_plugin
from hazardcommons_tables_polars import plugin as tables_plugin
from hazardcommons_validation_pandera import plugin as validation_plugin
from tests.conftest import FIXED_NOW, FIXTURES, TEST_RUN, FixedClock, make_source

THRESHOLDS = {"max_time_delta_seconds": 60, "max_distance_km": 100, "probable_min_score": 0.7}
ORIGINAL_USGS = (FIXTURES / "usgs" / "events.geojson").read_bytes()
CORRECTED_USGS = ORIGINAL_USGS.replace(b'"mag": 4.6', b'"mag": 4.8')


class SwitchableHttp:
    usgs_body = ORIGINAL_USGS

    def get(self, url, *, params=None, headers=None) -> HttpResponse:  # type: ignore[no-untyped-def]
        body = (FIXTURES / "fdsn" / "events.txt").read_bytes() if "fdsn" in url else SwitchableHttp.usgs_body
        return HttpResponse(url=url, status=200, content=body)


class OfflineDoubles:
    name = "offline-doubles"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        sources = [
            make_source(source_id="usgs-earthquakes", access_url="https://usgs.test/query", attribution_text=None),
            make_source(source_id="emsc-earthquakes", access_url="https://emsc.test/fdsnws/event/1/query"),
        ]
        ctx.bind(HttpClient, SwitchableHttp)
        ctx.bind(Clock, FixedClock, replace=True)
        ctx.bind(SourceCatalog, lambda: InMemorySourceCatalog(sources))


@pytest.fixture
def kernel(tmp_path: Path) -> Kernel:
    SwitchableHttp.usgs_body = ORIGINAL_USGS
    kernel = Kernel()
    kernel.install(filesystem_plugin, settings={"root": str(tmp_path)})
    kernel.install(tables_plugin, settings={"root": str(tmp_path)})
    kernel.install(validation_plugin, settings={"strict": True})
    kernel.install(usgs_plugin)
    kernel.install(fdsn_plugin, settings={"sources": ["emsc-earthquakes"]})
    kernel.install(matching_plugin)
    kernel.install(OfflineDoubles())
    return kernel


def _advance_clock(kernel: Kernel, hours: int) -> None:
    later = FixedClock(FIXED_NOW + timedelta(hours=hours))
    kernel.registry.bind(Clock, lambda: later, provider="test-clock", replace=True)


def _process_all(kernel: Kernel) -> None:
    for source_id in ("usgs-earthquakes", "emsc-earthquakes"):
        IngestSource(kernel.registry).run(source_id, FetchRequest())
        ProcessSource(kernel.registry, TEST_RUN).run(source_id)


def test_source_correction_is_tracked_compared_and_cited(kernel: Kernel) -> None:
    _process_all(kernel)
    BuildRelease(kernel.registry, TEST_RUN).run("r1")

    _advance_clock(kernel, hours=1)
    SwitchableHttp.usgs_body = CORRECTED_USGS
    IngestSource(kernel.registry).run("usgs-earthquakes", FetchRequest())
    ProcessSource(kernel.registry, TEST_RUN).run("usgs-earthquakes")
    changes = TrackSourceChanges(kernel.registry, TEST_RUN).run("usgs-earthquakes")
    BuildRelease(kernel.registry, TEST_RUN).run("r2")

    assert changes.changes_found == 1
    (change,) = kernel.registry.resolve(TableStore).read(changes.table)  # type: ignore[arg-type]
    assert (change["source_record_id"], change["field"]) == ("test0001", "primary_metric_value")
    assert (json.loads(change["value_before"]), json.loads(change["value_after"])) == (4.6, 4.8)
    assert change["attributed_to"] == "source"

    release_diff = CompareReleases(kernel.registry).run("r1", "r2").diff
    assert (release_diff.added, release_diff.removed) == ((), ())
    (modified,) = release_diff.modified
    assert modified.key == "usgs:test0001"
    assert [field_change.field for field_change in modified.changes] == ["primary_metric_value"]

    citations = {citation.key: citation for citation in CiteRelease(kernel.registry).run("r2")}
    assert set(citations) == {"hazardcommons_r2", "emsc-earthquakes", "usgs-earthquakes"}
    assert "consultado el 2026-01-01" in citations["usgs-earthquakes"].text
    assert citations["usgs-earthquakes"].pending_verification == ("texto de atribución exigido por la fuente",)
    assert citations["emsc-earthquakes"].pending_verification == ()


def test_unchanged_source_reports_no_corrections(kernel: Kernel) -> None:
    _process_all(kernel)
    _advance_clock(kernel, hours=1)
    IngestSource(kernel.registry).run("usgs-earthquakes", FetchRequest())
    result = TrackSourceChanges(kernel.registry, TEST_RUN).run("usgs-earthquakes")
    assert (result.changes_found, result.table) == (0, None)


def test_human_review_is_recorded_and_published(kernel: Kernel) -> None:
    _process_all(kernel)
    candidates = MatchEvents(kernel.registry, TEST_RUN, THRESHOLDS).run()
    tables = kernel.registry.resolve(TableStore)
    candidate_id = next(iter(tables.read(candidates.table)))["candidate_id"]

    review = ReviewMatch(kernel.registry).run(candidate_id, MatchDecision.CONFIRMED, "analista", "Misma solución QUI")
    manifest = BuildRelease(kernel.registry, TEST_RUN).run("reviewed")

    assert review.decision is MatchDecision.CONFIRMED
    published = {entry.dataset_id: entry.row_count for entry in manifest.datasets}
    assert published["match-reviews"] == 1


@pytest.mark.parametrize(
    ("candidate_id", "decision", "reviewer", "reason"),
    [
        ("missing", MatchDecision.CONFIRMED, "analista", "motivo"),
        ("any", MatchDecision.PROBABLE, "analista", "motivo"),
        ("any", MatchDecision.REJECTED, " ", "motivo"),
    ],
)
def test_invalid_reviews_are_rejected(
    kernel: Kernel, candidate_id: str, decision: MatchDecision, reviewer: str, reason: str
) -> None:
    _process_all(kernel)
    MatchEvents(kernel.registry, TEST_RUN, THRESHOLDS).run()
    with pytest.raises(InvalidReviewError):
        ReviewMatch(kernel.registry).run(candidate_id, decision, reviewer, reason)
