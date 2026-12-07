"""Comparación campo a campo entre versiones de una fila y entre conjuntos de filas identificadas por una clave."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class FieldChange:
    field: str
    before: Any
    after: Any


@dataclass(frozen=True, slots=True)
class RecordChange:
    key: str
    changes: tuple[FieldChange, ...]


@dataclass(frozen=True, slots=True)
class RowSetDiff:
    added: tuple[str, ...]
    removed: tuple[str, ...]
    modified: tuple[RecordChange, ...]


def changed_fields(
    before: Mapping[str, Any], after: Mapping[str, Any], ignored_fields: frozenset[str]
) -> tuple[FieldChange, ...]:
    compared_fields = sorted((set(before) | set(after)) - ignored_fields)
    return tuple(
        FieldChange(field, before.get(field), after.get(field))
        for field in compared_fields
        if before.get(field) != after.get(field)
    )


def diff_row_sets(
    rows_before: Iterable[Mapping[str, Any]],
    rows_after: Iterable[Mapping[str, Any]],
    *,
    key: str,
    ignored_fields: frozenset[str],
) -> RowSetDiff:
    before_by_key = {str(row[key]): row for row in rows_before}
    after_by_key = {str(row[key]): row for row in rows_after}
    shared_keys = sorted(before_by_key.keys() & after_by_key.keys())
    modified = (
        RecordChange(row_key, changes)
        for row_key in shared_keys
        if (changes := changed_fields(before_by_key[row_key], after_by_key[row_key], ignored_fields))
    )
    return RowSetDiff(
        added=tuple(sorted(after_by_key.keys() - before_by_key.keys())),
        removed=tuple(sorted(before_by_key.keys() - after_by_key.keys())),
        modified=tuple(modified),
    )
