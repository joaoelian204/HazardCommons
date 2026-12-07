from datetime import UTC, datetime
from pathlib import Path

from hazardcommons_core.config import KernelConfig, load_sources
from hazardcommons_core.domain import Permission, SourceStatus
from hazardcommons_core.ports import FetchRequest
from tests.conftest import make_source

REPO = Path(__file__).resolve().parents[2]


def test_complete_source_has_no_blockers() -> None:
    assert make_source().activation_blockers() == []


def test_unknown_terms_block_activation() -> None:
    blockers = make_source(raw_retention=Permission.UNKNOWN).activation_blockers()
    assert any("raw_retention" in b for b in blockers)


def test_unknown_retention_means_do_not_store_raw() -> None:
    assert not make_source(raw_retention=Permission.UNKNOWN).may_store_raw


def test_repository_registry_loads_and_no_source_is_falsely_active() -> None:
    cfg = KernelConfig.from_toml(REPO / "hazardcommons.toml")
    assert cfg.sources_path is not None
    for source in load_sources(cfg.sources_path):
        if source.status is SourceStatus.ACTIVE:
            assert source.activation_blockers() == [], source.source_id


def test_fetch_request_interprets_naive_dates_as_utc() -> None:
    request = FetchRequest(start=datetime(2026, 1, 1))
    assert request.start == datetime(2026, 1, 1, tzinfo=UTC)
