from pathlib import Path

import pytest

from hazardcommons_core.domain import ArtifactRef
from hazardcommons_storage_filesystem import FilesystemArtifactStore
from tests.contracts.artifact_store import T0, ArtifactStoreContract, _artifact


class TestFilesystemArtifactStore(ArtifactStoreContract):
    @pytest.fixture
    def store(self, tmp_path: Path) -> FilesystemArtifactStore:
        return FilesystemArtifactStore(tmp_path)


def test_detects_tampered_artifact(tmp_path: Path) -> None:
    store = FilesystemArtifactStore(tmp_path)
    ref: ArtifactRef = store.put(_artifact(at=T0), retain_content=True)
    assert ref.location is not None
    Path(ref.location).write_bytes(b"tampered")
    with pytest.raises(OSError):
        store.get(ref)
