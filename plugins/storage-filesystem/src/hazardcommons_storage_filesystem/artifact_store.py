"""Bronze inmutable y direccionado por contenido.

Estructura::

    <root>/bronze/<source_id>/objects/<sha[:2]>/<sha256>          bytes originales (si se permite)
    <root>/bronze/<source_id>/retrievals/<utc>_<sha[:12]>.json    metadatos de cada recuperación
"""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

from hazardcommons_core.domain import ArtifactRef, SourceArtifact, sha256_hex


class ImmutableArtifactError(FileExistsError):
    pass


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, prefix=".tmp-") as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    Path(tmp.name).replace(path)


class FilesystemArtifactStore:
    def __init__(self, root: Path) -> None:
        self._root = Path(root) / "bronze"

    def put(self, artifact: SourceArtifact, *, retain_content: bool) -> ArtifactRef:
        if sha256_hex(artifact.content) != artifact.sha256:
            raise ValueError("El checksum del artefacto no coincide con su contenido.")

        base = self._root / artifact.source_id
        location: str | None = None
        if retain_content:
            obj = base / "objects" / artifact.sha256[:2] / artifact.sha256
            # Mismo hash = mismos bytes: no se reescribe nunca.
            if not obj.exists():
                _atomic_write(obj, artifact.content)
            location = str(obj)

        stamp = artifact.retrieved_at.astimezone(UTC).strftime("%Y-%m-%dT%H-%M-%S.%fZ")
        meta_path = base / "retrievals" / f"{stamp}_{artifact.sha256[:12]}.json"
        if meta_path.exists():
            raise ImmutableArtifactError(f"La recuperación ya está registrada: {meta_path}")

        meta = {
            "source_id": artifact.source_id,
            "url": artifact.url,
            "retrieved_at": artifact.retrieved_at.astimezone(UTC).isoformat(),
            "sha256": artifact.sha256,
            "size_bytes": len(artifact.content),
            "media_type": artifact.media_type,
            "http_status": artifact.http_status,
            "request_params": dict(artifact.request_params),
            "content_retained": retain_content,
            "location": location,
        }
        _atomic_write(meta_path, json.dumps(meta, indent=2, sort_keys=True).encode("utf-8"))
        return ArtifactRef(
            source_id=artifact.source_id,
            sha256=artifact.sha256,
            retrieved_at=artifact.retrieved_at,
            content_retained=retain_content,
            location=location,
            url=artifact.url,
        )

    def get(self, ref: ArtifactRef) -> bytes:
        if not ref.content_retained or ref.location is None:
            raise LookupError(f"El contenido de {ref.sha256[:12]} no se retuvo (términos de '{ref.source_id}').")
        data = Path(ref.location).read_bytes()
        if sha256_hex(data) != ref.sha256:
            raise OSError(f"Checksum no coincide en {ref.location}: el artefacto fue alterado.")
        return data

    def list(self, source_id: str) -> Iterator[ArtifactRef]:
        for meta_path in sorted((self._root / source_id / "retrievals").glob("*.json")):
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            yield ArtifactRef(
                source_id=meta["source_id"],
                sha256=meta["sha256"],
                retrieved_at=datetime.fromisoformat(meta["retrieved_at"]),
                content_retained=meta["content_retained"],
                location=meta["location"],
                url=meta["url"],
            )
