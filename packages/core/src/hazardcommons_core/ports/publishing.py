"""Publicación atómica (stage -> commit/abort) y lectura de releases ya publicadas. Un fallo nunca toca la última release válida."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from hazardcommons_core.domain.releases import ReleaseManifest
from hazardcommons_core.ports.storage import TableRef


class ReleaseExistsError(FileExistsError):
    pass


class ReleaseNotFoundError(LookupError):
    pass


@dataclass(frozen=True, slots=True)
class StagedRelease:
    release: str
    staging_location: str


@runtime_checkable
class Publisher(Protocol):
    def stage(self, release: str) -> StagedRelease: ...

    def commit(self, staged: StagedRelease, manifest: ReleaseManifest, documents: Mapping[str, str]) -> str: ...

    def abort(self, staged: StagedRelease) -> None: ...

    def latest_manifest(self) -> ReleaseManifest | None: ...

    def releases(self) -> list[str]: ...

    def manifest(self, release: str) -> ReleaseManifest: ...

    def release_tables(self, release: str) -> dict[str, TableRef]: ...
