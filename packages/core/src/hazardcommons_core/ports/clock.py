"""Reloj inyectable para que las pruebas sean deterministas."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Protocol, runtime_checkable


@runtime_checkable
class Clock(Protocol):
    def now(self) -> datetime:
        """Instante actual en UTC (con tzinfo)."""
        ...


class SystemClock:
    """Implementación por defecto que el kernel enlaza bajo el proveedor ``core``."""

    def now(self) -> datetime:
        return datetime.now(UTC)
