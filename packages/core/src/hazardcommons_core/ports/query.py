"""Consultas analíticas locales sobre datasets publicados."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class QueryEngine(Protocol):
    def query(self, sql: str, params: Sequence[Any] | None = None) -> list[Mapping[str, Any]]: ...
