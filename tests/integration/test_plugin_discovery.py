"""Los plugins instalados se descubren por entry points y se acoplan/desacoplan por config."""

from pathlib import Path

from hazardcommons_core.config import KernelConfig
from hazardcommons_core.kernel import Kernel
from hazardcommons_core.ports import ArtifactStore, HttpClient, QueryEngine

REPO = Path(__file__).resolve().parents[2]


def test_boot_with_repository_config_couples_all_default_plugins() -> None:
    kernel = Kernel.boot(KernelConfig.from_toml(REPO / "hazardcommons.toml"))
    names = {p.name for p in kernel.plugins}
    assert {"storage-filesystem", "connector-usgs", "http-httpx", "query-duckdb"} <= names
    assert kernel.registry.is_bound(HttpClient)
    assert "usgs-earthquakes" in kernel.registry.connector_ids()


def test_disabled_plugin_is_decoupled_without_uninstalling() -> None:
    config = KernelConfig(disabled=frozenset({"query-duckdb"}))
    kernel = Kernel.boot(config)
    assert not kernel.registry.is_bound(QueryEngine)
    assert kernel.registry.is_bound(ArtifactStore)


def test_explicit_enabled_list_couples_only_those() -> None:
    kernel = Kernel.boot(KernelConfig(enabled=("storage-filesystem",)))
    assert [p.name for p in kernel.plugins] == ["storage-filesystem"]
