"""Validación de datos tabulares."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any, Literal, Protocol, runtime_checkable


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    rule: str
    message: str
    severity: Literal["error", "warning"] = "error"
    row_key: str | None = None


@dataclass(frozen=True, slots=True)
class ValidationReport:
    dataset_id: str
    rows_checked: int
    issues: tuple[ValidationIssue, ...] = ()

    @property
    def passed(self) -> bool:
        return not any(issue.severity == "error" for issue in self.issues)


@runtime_checkable
class Validator(Protocol):
    def validate(self, dataset_id: str, rows: Iterable[Mapping[str, Any]]) -> ValidationReport: ...
