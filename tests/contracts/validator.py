"""Reusable behavioral contract for ``Validator`` implementations."""

from __future__ import annotations

from typing import Any

from hazardcommons_core.ports import Validator
from tests.contracts.table_store import event_row


class ValidatorContract:
    def test_implements_port(self, validator: Validator) -> None:
        assert isinstance(validator, Validator)

    def test_accepts_valid_rows_and_reports_row_count(self, validator: Validator) -> None:
        report = validator.validate("physical-events", [event_row("a"), event_row("b")])
        assert report.dataset_id == "physical-events"
        assert report.rows_checked == 2
        assert report.passed

    def test_rejects_out_of_range_coordinates_and_duplicate_ids(self, validator: Validator) -> None:
        invalid: dict[str, Any] = event_row("duplicate")
        invalid["latitude"] = 91.0
        report = validator.validate("physical-events", [invalid, event_row("duplicate")])
        assert not report.passed
        assert len(report.issues) >= 2

    def test_unknown_contract_is_reported_as_failure(self, validator: Validator) -> None:
        report = validator.validate("unknown-dataset", [event_row()])
        assert not report.passed
        assert report.rows_checked == 1


__all__ = ["ValidatorContract"]
