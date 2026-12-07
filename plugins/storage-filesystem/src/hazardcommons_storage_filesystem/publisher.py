"""Publicador en disco: staging -> rename atómico a releases/<versión> -> symlink `latest` reemplazado atómicamente.

Las rutas de `release_tables` son relativas a la misma raíz que usa el `TableStore` (por defecto `data`).

Estructura::

    <root>/gold/.staging/<release>/      en construcción (se borra si falla)
    <root>/gold/releases/<release>/      inmutable: datasets + manifest.json + documentos
    <root>/gold/latest -> releases/<release>
"""

from __future__ import annotations

import json
import os
import shutil
from collections.abc import Mapping
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any

from hazardcommons_core.domain import DatasetEntry, ReleaseManifest
from hazardcommons_core.ports import ReleaseExistsError, ReleaseNotFoundError, StagedRelease, TableRef

MANIFEST_FILE = "manifest.json"
STAGING_DIR = "gold/.staging"
RELEASES_DIR = "gold/releases"
LATEST_LINK = "gold/latest"


def manifest_to_json(manifest: ReleaseManifest) -> str:
    def encode(value: Any) -> Any:
        if isinstance(value, datetime):
            return value.isoformat()
        raise TypeError(f"Tipo no serializable: {type(value).__name__}")

    return json.dumps(asdict(manifest), indent=2, ensure_ascii=False, default=encode)


def manifest_from_json(text: str) -> ReleaseManifest:
    raw = json.loads(text)
    datasets = tuple(
        DatasetEntry(**{**entry, "source_ids": tuple(entry["source_ids"])}) for entry in raw.pop("datasets")
    )
    return ReleaseManifest(**{**raw, "created_at": datetime.fromisoformat(raw["created_at"]), "datasets": datasets})


class FilesystemPublisher:
    def __init__(self, root: Path) -> None:
        self._root = Path(root)

    def stage(self, release: str) -> StagedRelease:
        if (self._root / RELEASES_DIR / release).exists():
            raise ReleaseExistsError(f"La release '{release}' ya existe y es inmutable.")
        staging_location = f"{STAGING_DIR}/{release}"
        staging_path = self._root / staging_location
        shutil.rmtree(staging_path, ignore_errors=True)
        staging_path.mkdir(parents=True)
        return StagedRelease(release, staging_location)

    def commit(self, staged: StagedRelease, manifest: ReleaseManifest, documents: Mapping[str, str]) -> str:
        staging_path = self._root / staged.staging_location
        (staging_path / MANIFEST_FILE).write_text(manifest_to_json(manifest), encoding="utf-8")
        for file_name, content in documents.items():
            (staging_path / file_name).write_text(content, encoding="utf-8")

        release_path = self._root / RELEASES_DIR / staged.release
        release_path.parent.mkdir(parents=True, exist_ok=True)
        if release_path.exists():
            raise ReleaseExistsError(f"La release '{staged.release}' ya existe y es inmutable.")
        staging_path.rename(release_path)
        self._point_latest_to(release_path)
        return str(release_path)

    def abort(self, staged: StagedRelease) -> None:
        shutil.rmtree(self._root / staged.staging_location, ignore_errors=True)

    def latest_manifest(self) -> ReleaseManifest | None:
        manifest_path = self._root / LATEST_LINK / MANIFEST_FILE
        if not manifest_path.exists():
            return None
        return manifest_from_json(manifest_path.read_text(encoding="utf-8"))

    def releases(self) -> list[str]:
        releases_dir = self._root / RELEASES_DIR
        return sorted(path.name for path in releases_dir.iterdir() if path.is_dir()) if releases_dir.exists() else []

    def manifest(self, release: str) -> ReleaseManifest:
        manifest_path = self._root / RELEASES_DIR / release / MANIFEST_FILE
        if not manifest_path.exists():
            raise ReleaseNotFoundError(
                f"No existe la release '{release}'. Publicadas: {', '.join(self.releases()) or 'ninguna'}."
            )
        return manifest_from_json(manifest_path.read_text(encoding="utf-8"))

    def release_tables(self, release: str) -> dict[str, TableRef]:
        return {
            entry.dataset_id: TableRef(
                dataset_id=entry.dataset_id,
                location=f"{RELEASES_DIR}/{release}/{entry.path}",
                sha256=entry.sha256,
                row_count=entry.row_count or 0,
            )
            for entry in self.manifest(release).datasets
        }

    def _point_latest_to(self, release_path: Path) -> None:
        latest_link = self._root / LATEST_LINK
        temporary_link = latest_link.with_name(".latest.tmp")
        temporary_link.unlink(missing_ok=True)
        temporary_link.symlink_to(os.path.relpath(release_path, latest_link.parent))
        temporary_link.replace(latest_link)
