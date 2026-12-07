"""Acceso HTTP. Los timeouts, reintentos y User-Agent los aplica el adaptador."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable


class HttpStatusError(RuntimeError):
    def __init__(self, url: str, status: int) -> None:
        super().__init__(f"HTTP {status} al solicitar {url}")
        self.url = url
        self.status = status


@dataclass(frozen=True, slots=True)
class HttpResponse:
    url: str
    status: int
    content: bytes
    headers: Mapping[str, str] = field(default_factory=dict)
    media_type: str | None = None


@runtime_checkable
class HttpClient(Protocol):
    def get(
        self,
        url: str,
        *,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> HttpResponse:
        """GET con timeouts explícitos y reintentos acotados con backoff y jitter.

        Debe limitar tamaño de respuesta y redirecciones (entrada no confiable).
        """
        ...
