"""Caso de uso: recuperar una fuente y guardarla en bronze."""

from __future__ import annotations

from dataclasses import dataclass

from hazardcommons_core.domain.records import ArtifactRef
from hazardcommons_core.domain.sources import INGESTIBLE_STATUSES
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.clock import Clock
from hazardcommons_core.ports.connector import FetchRequest
from hazardcommons_core.ports.http import HttpClient
from hazardcommons_core.ports.storage import ArtifactStore


class SourceNotIngestibleError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class IngestResult:
    source_id: str
    artifacts: tuple[ArtifactRef, ...]
    content_retained: bool


class IngestSource:
    """Orquesta conector + HTTP + almacén sin conocer ninguna tecnología concreta.

    La política de retención sale del registro de fuentes: si los términos no
    permiten guardar el archivo, solo se conservan metadatos y checksum.
    """

    def __init__(self, registry: Registry) -> None:
        self._registry = registry

    def run(self, source_id: str, request: FetchRequest, *, allow_inactive: bool = False) -> IngestResult:
        connector = self._registry.connector(source_id)
        source = connector.source
        if source.status not in INGESTIBLE_STATUSES and not allow_inactive:
            raise SourceNotIngestibleError(
                f"La fuente '{source_id}' está en estado '{source.status}'. Solo se ingieren "
                "fuentes 'active' o 'degraded' (ver docs/fuentes/onboarding.md)."
            )

        http = self._registry.resolve(HttpClient)
        clock = self._registry.resolve(Clock)
        store = self._registry.resolve(ArtifactStore)

        refs = tuple(
            store.put(artifact, retain_content=source.may_store_raw)
            for artifact in connector.fetch(request, http, clock)
        )
        return IngestResult(source_id, refs, content_retained=source.may_store_raw)
