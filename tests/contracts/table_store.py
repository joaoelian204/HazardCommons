"""Reusable behavioral contract for ``TableStore`` implementations."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from hazardcommons_core.application.rows import physical_event_row
from hazardcommons_core.domain import Measured, PhysicalEvent, Provenance, ValueStatus
from hazardcommons_core.ports import TableStore

EVENT_TIME = datetime(2026, 1, 1, tzinfo=UTC)


def event_row(event_id: str = "event-1") -> dict[str, Any]:
    event = PhysicalEvent(
        event_id=event_id,
        hazard_taxonomy_code="geo.earthquake",
        hazard_type="earthquake",
        event_start_utc=EVENT_TIME,
        primary_metric=Measured(None, ValueStatus.UNKNOWN),
    )
    provenance = Provenance("test-source", event_id, EVENT_TIME, "contract", "0.1.0")
    return physical_event_row(event, provenance)


class TableStoreContract:
    def test_implements_port(self, store: TableStore) -> None:
        assert isinstance(store, TableStore)

    def test_roundtrip_preserves_rows_and_null_values(self, store: TableStore) -> None:
        original = event_row()
        ref = store.write("silver/physical-events", [original])

        assert ref.row_count == 1
        assert len(ref.sha256) == 64
        (row,) = store.read(ref)
        assert row["event_id"] == original["event_id"]
        assert row["primary_metric_value"] is None
        assert row["primary_metric_status"] == "unknown"

    def test_list_returns_partition_metadata_and_all_rows(self, store: TableStore) -> None:
        store.write("silver/physical-events", [event_row("a")], partition={"source_id": "source-a"})
        store.write("silver/physical-events", [event_row("b")], partition={"source_id": "source-b"})

        refs = store.list("silver/physical-events")
        assert len(refs) == 2
        assert {tuple(ref.partition.items()) for ref in refs} == {
            (("source_id", "source-a"),),
            (("source_id", "source-b"),),
        }
        assert {row["event_id"] for ref in refs for row in store.read(ref)} == {"a", "b"}

    def test_empty_write_is_readable(self, store: TableStore) -> None:
        ref = store.write("silver/physical-events", [])
        assert ref.row_count == 0
        assert list(store.read(ref)) == []


__all__ = ["TableStoreContract"]
