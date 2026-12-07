from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from hazardcommons_core.application.rows import physical_event_row
from hazardcommons_core.domain import Measured, PhysicalEvent, Provenance, ValueStatus
from hazardcommons_query_duckdb import DuckDBQueryEngine
from hazardcommons_tables_polars import PolarsParquetTableStore
from hazardcommons_tables_polars.adapter import contract_schema
from hazardcommons_validation_pandera import PanderaValidator
from tests.contracts.table_store import TableStoreContract
from tests.contracts.validator import ValidatorContract

EVENT_TIME = datetime(2026, 1, 1, tzinfo=UTC)


class TestPolarsParquetTableStore(TableStoreContract):
    @pytest.fixture
    def store(self, tmp_path: Path) -> PolarsParquetTableStore:
        return PolarsParquetTableStore(root=tmp_path, compression="zstd")


class TestPanderaValidator(ValidatorContract):
    @pytest.fixture
    def validator(self) -> PanderaValidator:
        return PanderaValidator(strict=True)


def _row(event_id: str = "e1", **overrides: Any) -> dict[str, Any]:
    event = PhysicalEvent(
        event_id=event_id,
        hazard_taxonomy_code="geo.earthquake",
        hazard_type="earthquake",
        event_start_utc=EVENT_TIME,
        primary_metric=Measured(None, ValueStatus.UNKNOWN),
    )
    provenance = Provenance("src", event_id, EVENT_TIME, "test", "0.1.0")
    return {**physical_event_row(event, provenance), **overrides}


def test_parquet_roundtrip_preserves_nulls_and_partition(tmp_path: Path) -> None:
    store = PolarsParquetTableStore(root=tmp_path, compression="zstd")
    ref = store.write("silver/physical-events", [_row()], partition={"source_id": "src"})
    assert ref.row_count == 1
    assert store.list("silver/physical-events")[0].partition == {"source_id": "src"}
    (row,) = store.read(ref)
    assert row["primary_metric_value"] is None
    assert row["primary_metric_status"] == "unknown"


def test_valid_rows_pass() -> None:
    assert PanderaValidator(strict=True).validate("physical-events", [_row("a"), _row("b")]).passed


def test_out_of_range_coordinates_and_duplicates_fail() -> None:
    report = PanderaValidator(strict=True).validate("physical-events", [_row("a", latitude=95.0), _row("a")])
    assert not report.passed
    assert len(report.issues) >= 2


def test_unknown_dataset_fails_without_contract() -> None:
    assert not PanderaValidator(strict=True).validate("nope", [_row()]).passed


def test_duckdb_exposes_only_existing_parquet_views(tmp_path: Path) -> None:
    PolarsParquetTableStore(root=tmp_path, compression="zstd").write("gold/physical-events", [_row("a"), _row("b")])
    engine = DuckDBQueryEngine(
        database=":memory:",
        read_only=True,
        views={"events": f"{tmp_path}/gold/physical-events/*.parquet", "missing": f"{tmp_path}/none/*.parquet"},
    )
    assert engine.available_views() == ["events"]
    assert engine.query("SELECT count(*) AS total FROM events") == [{"total": 2}]


def test_duckdb_reports_timestamps_in_utc_regardless_of_machine(tmp_path: Path) -> None:
    PolarsParquetTableStore(root=tmp_path, compression="zstd").write("gold/events", [_row("a")])
    engine = DuckDBQueryEngine(
        database=":memory:", read_only=True, views={"events": f"{tmp_path}/gold/events/*.parquet"}
    )
    (row,) = engine.query("SELECT event_start_utc FROM events")
    assert row["event_start_utc"].utcoffset().total_seconds() == 0


def test_contract_types_keep_empty_columns_compatible_across_partitions(tmp_path: Path) -> None:
    store = PolarsParquetTableStore(root=tmp_path, compression="zstd")
    without_country = _row("a")
    with_country = {**_row("b"), "country_iso3": "ECU"}
    store.write("silver/physical-events", [without_country], partition={"source_id": "s1"})
    store.write("silver/physical-events", [with_country], partition={"source_id": "s2"})
    engine = DuckDBQueryEngine(
        database=":memory:", read_only=True, views={"events": f"{tmp_path}/silver/physical-events/**/*.parquet"}
    )
    assert engine.query("SELECT count(*) AS total, count(country_iso3) AS with_country FROM events") == [
        {"total": 2, "with_country": 1}
    ]
    assert contract_schema("gold/.staging/r1/physical-events") is not None


def test_missing_dataset_with_contract_becomes_an_empty_typed_view(tmp_path: Path) -> None:
    engine = DuckDBQueryEngine(
        database=":memory:", read_only=True, views={"reviews": f"{tmp_path}/silver/figure-reviews/**/*.parquet"}
    )
    assert engine.query("SELECT count(*) AS total, count(reviewed_at) AS dated FROM reviews") == [
        {"total": 0, "dated": 0}
    ]
