"""Caso de uso real + plugin real de almacenamiento + conector/HTTP falsos. Sin red."""

from pathlib import Path

import pytest

from hazardcommons_core.application import IngestSource, SourceNotIngestibleError
from hazardcommons_core.domain import Permission, SourceStatus
from hazardcommons_core.kernel import PLUGIN_API_VERSION, Kernel, PluginContext
from hazardcommons_core.ports import ArtifactStore, Clock, FetchRequest, HttpClient
from hazardcommons_storage_filesystem import plugin as filesystem_plugin
from tests.conftest import FakeConnectorPlugin, FakeHttp, FixedClock, make_source


class TestDoubles:
    name = "test-doubles"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        ctx.bind(HttpClient, FakeHttp)
        ctx.bind(Clock, FixedClock, replace=True)


def _kernel(tmp_path: Path, **source_overrides: object) -> Kernel:
    kernel = Kernel()
    kernel.install(filesystem_plugin, settings={"root": str(tmp_path)})
    kernel.install(TestDoubles())
    kernel.install(FakeConnectorPlugin(make_source(**source_overrides)))
    return kernel


def test_ingest_stores_raw_bytes_and_retrieval_metadata(tmp_path: Path) -> None:
    kernel = _kernel(tmp_path)
    result = IngestSource(kernel.registry).run("fake-source", FetchRequest())

    assert len(result.artifacts) == 1
    store = kernel.registry.resolve(ArtifactStore)
    assert store.get(result.artifacts[0]) == b'{"features": []}'


def test_ingest_respects_source_terms_on_retention(tmp_path: Path) -> None:
    kernel = _kernel(tmp_path, raw_retention=Permission.PROHIBITED)
    result = IngestSource(kernel.registry).run("fake-source", FetchRequest())
    assert not result.artifacts[0].content_retained
    assert not list(tmp_path.rglob("objects"))


def test_inactive_source_is_not_ingested(tmp_path: Path) -> None:
    kernel = _kernel(tmp_path, status=SourceStatus.CANDIDATE)
    with pytest.raises(SourceNotIngestibleError):
        IngestSource(kernel.registry).run("fake-source", FetchRequest())
