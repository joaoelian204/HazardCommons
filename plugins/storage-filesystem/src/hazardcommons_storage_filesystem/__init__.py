"""Plugin `storage-filesystem`: provee `ArtifactStore` (bronze) y `Publisher` (gold) sobre disco local."""

from pathlib import Path

from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import ArtifactStore, Publisher
from hazardcommons_storage_filesystem.artifact_store import FilesystemArtifactStore, ImmutableArtifactError
from hazardcommons_storage_filesystem.publisher import FilesystemPublisher


class FilesystemStoragePlugin:
    name = "storage-filesystem"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        data_root = Path(ctx.settings.get("root", "data"))
        ctx.bind(ArtifactStore, lambda: FilesystemArtifactStore(data_root))
        ctx.bind(Publisher, lambda: FilesystemPublisher(data_root))


plugin = FilesystemStoragePlugin()

__all__ = [
    "FilesystemArtifactStore",
    "FilesystemPublisher",
    "FilesystemStoragePlugin",
    "ImmutableArtifactError",
    "plugin",
]
