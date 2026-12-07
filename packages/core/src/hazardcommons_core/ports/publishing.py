"""Publicación atómica: stage -> commit/abort. Un fallo nunca toca la última release válida."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from hazardcommons_core.domain.releases import ReleaseManifest


class ReleaseExistsError(FileExistsError):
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
