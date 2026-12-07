"""Contrato reutilizable: todo plugin que provea ``ArtifactStore`` debe pasarlo.

Uso: subclasear ``ArtifactStoreContract`` y definir el fixture ``store``.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from hazardcommons_core.domain import SourceArtifact
from hazardcommons_core.ports import ArtifactStore

T0 = datetime(2026, 1, 1, tzinfo=UTC)


def _artifact(content: bytes = b"original-bytes", at: datetime = T0) -> SourceArtifact:
    return SourceArtifact.from_bytes(
        source_id="fake-source", url="https://example.test/api", retrieved_at=at, content=content
    )


class ArtifactStoreContract:
    def test_implements_port(self, store: ArtifactStore) -> None:
        assert isinstance(store, ArtifactStore)

    def test_roundtrip_preserves_exact_bytes(self, store: ArtifactStore) -> None:
        ref = store.put(_artifact(), retain_content=True)
        assert store.get(ref) == b"original-bytes"

    def test_metadata_only_when_retention_not_allowed(self, store: ArtifactStore) -> None:
        ref = store.put(_artifact(), retain_content=False)
        assert not ref.content_retained
        assert ref.sha256 == _artifact().sha256
        with pytest.raises(LookupError):
            store.get(ref)

    def test_same_retrieval_cannot_be_recorded_twice(self, store: ArtifactStore) -> None:
        store.put(_artifact(), retain_content=True)
        with pytest.raises(FileExistsError):
            store.put(_artifact(), retain_content=True)

    def test_every_retrieval_is_kept_in_history(self, store: ArtifactStore) -> None:
        store.put(_artifact(b"v1", T0), retain_content=True)
        store.put(_artifact(b"v2", T0 + timedelta(days=1)), retain_content=True)
        refs = list(store.list("fake-source"))
        assert [store.get(r) for r in refs] == [b"v1", b"v2"]

    def test_rejects_artifact_whose_checksum_does_not_match(self, store: ArtifactStore) -> None:
        bad = SourceArtifact(source_id="fake-source", url="u", retrieved_at=T0, content=b"x", sha256="0" * 64)
        with pytest.raises(ValueError):
            store.put(bad, retain_content=True)
