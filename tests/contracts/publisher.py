"""Reusable behavioral contract for immutable ``Publisher`` implementations."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from hazardcommons_core.domain import DatasetEntry, ReleaseManifest
from hazardcommons_core.ports import Publisher, ReleaseExistsError, ReleaseNotFoundError

CREATED_AT = datetime(2026, 1, 1, tzinfo=UTC)
RELEASE = "contract-release"


def manifest(release: str = RELEASE) -> ReleaseManifest:
    return ReleaseManifest(
        release=release,
        created_at=CREATED_AT,
        pipeline_version="contract",
        schema_version="0.1.0",
        datasets=(
            DatasetEntry(
                dataset_id="physical-events",
                path="physical-events/part-000.parquet",
                format="parquet",
                sha256="a" * 64,
                source_ids=("test-source",),
                row_count=1,
            ),
        ),
    )


class PublisherContract:
    def test_implements_port(self, publisher: Publisher) -> None:
        assert isinstance(publisher, Publisher)

    def test_commit_publishes_manifest_documents_and_tables(self, publisher: Publisher) -> None:
        staged = publisher.stage(RELEASE)
        location = publisher.commit(staged, manifest(), {"README.txt": "published"})

        assert location
        assert publisher.latest_manifest() == manifest()
        assert publisher.manifest(RELEASE) == manifest()
        assert publisher.releases() == [RELEASE]
        assert publisher.release_tables(RELEASE)["physical-events"].row_count == 1
        with pytest.raises(ReleaseExistsError):
            publisher.stage(RELEASE)

    def test_abort_leaves_latest_release_unchanged(self, publisher: Publisher) -> None:
        first = publisher.stage("first")
        publisher.commit(first, manifest("first"), {})
        staged = publisher.stage("aborted")
        publisher.abort(staged)

        assert publisher.latest_manifest() == manifest("first")
        assert publisher.releases() == ["first"]

    def test_unknown_release_has_explicit_error(self, publisher: Publisher) -> None:
        with pytest.raises(ReleaseNotFoundError):
            publisher.manifest("missing")


__all__ = ["PublisherContract", "manifest"]
