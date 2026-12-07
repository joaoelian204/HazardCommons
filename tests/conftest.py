"""Dobles de prueba compartidos. Ningún test ordinario usa red."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from datetime import UTC, datetime
from pathlib import Path

import pytest

from hazardcommons_core.domain import (
    AccessMethod,
    ImpactRecord,
    Permission,
    PhysicalEvent,
    Source,
    SourceArtifact,
    SourceRecord,
    SourceStatus,
)
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, HttpResponse, RunContext

FIXED_NOW = datetime(2026, 1, 1, tzinfo=UTC)
FIXTURES = Path(__file__).parent / "fixtures"
TEST_RUN = RunContext(pipeline_version="test", schema_version="0.1.0")


class FixedClock:
    def __init__(self, now: datetime = FIXED_NOW) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


class FakeHttp:
    def __init__(self, body: bytes = b'{"features": []}') -> None:
        self.body = body
        self.calls: list[str] = []

    def get(
        self,
        url: str,
        *,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> HttpResponse:
        self.calls.append(url)
        return HttpResponse(url=url, status=200, content=self.body, media_type="application/json")


def make_source(**overrides: object) -> Source:
    data: dict[str, object] = {
        "source_id": "fake-source",
        "institution_name": "Fake Institute",
        "dataset_name": "Fake dataset",
        "official_landing_url": "https://example.test/",
        "access_method": AccessMethod.API,
        "status": SourceStatus.ACTIVE,
        "access_url": "https://example.test/api",
        "format": "json",
        "terms_url": "https://example.test/terms",
        "attribution_text": "Fake Institute",
        "raw_retention": Permission.ALLOWED,
        "redistribution": Permission.ALLOWED,
    }
    data.update(overrides)
    return Source(**data)  # type: ignore[arg-type]


class FakeConnector:
    def __init__(self, source: Source) -> None:
        self._source = source

    @property
    def source(self) -> Source:
        return self._source

    def fetch(self, request: FetchRequest, http: HttpClient, clock: Clock) -> Iterator[SourceArtifact]:
        response = http.get(self._source.access_url or "")
        yield SourceArtifact.from_bytes(
            source_id=self._source.source_id,
            url=response.url,
            retrieved_at=clock.now(),
            content=response.content,
            http_status=response.status,
        )

    def parse(self, artifact: SourceArtifact, run: RunContext) -> Iterator[SourceRecord]:
        return iter(())

    def normalize(self, record: SourceRecord) -> Iterator[PhysicalEvent | ImpactRecord]:
        return iter(())


class FakeConnectorPlugin:
    name = "fake-connector"
    api_version = PLUGIN_API_VERSION

    def __init__(self, source: Source) -> None:
        self._source = source

    def register(self, ctx: PluginContext) -> None:
        ctx.add_connector(self._source.source_id, lambda: FakeConnector(self._source))


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock()
