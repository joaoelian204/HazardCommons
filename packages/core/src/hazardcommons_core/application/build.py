"""Caso de uso silver -> gold: release inmutable con cada dataset disponible, manifiesto y diccionario generados de la salida real.

Se publica cada dataset que exista en silver (eventos, series, fases ENSO, candidatos, revisiones, cambios, transformaciones).
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import Any

from hazardcommons_core.application.lineage import LineageRecorder, silver_path
from hazardcommons_core.application.process import NothingToProcessError, ValidationFailedError
from hazardcommons_core.domain.contracts import (
    ENSO_PHASES,
    FIGURE_REVIEWS,
    MATCH_CANDIDATES,
    MATCH_REVIEWS,
    PHYSICAL_EVENTS,
    REPORTED_FIGURES,
    SCHEMA_VERSION,
    SERIES_OBSERVATIONS,
    SITUATION_REPORTS,
    SOURCE_RECORD_CHANGES,
    TERRITORIAL_UNITS,
    TRANSFORMATIONS,
    render_data_dictionary,
)
from hazardcommons_core.domain.releases import DatasetEntry, ReleaseManifest
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.clock import Clock
from hazardcommons_core.ports.connector import RunContext
from hazardcommons_core.ports.publishing import Publisher, StagedRelease
from hazardcommons_core.ports.storage import TableRef, TableStore
from hazardcommons_core.ports.validation import Validator

PUBLISHABLE_DATASETS = (
    PHYSICAL_EVENTS,
    SERIES_OBSERVATIONS,
    ENSO_PHASES,
    SITUATION_REPORTS,
    TERRITORIAL_UNITS,
    REPORTED_FIGURES,
    FIGURE_REVIEWS,
    MATCH_CANDIDATES,
    MATCH_REVIEWS,
    SOURCE_RECORD_CHANGES,
    TRANSFORMATIONS,
)
SOURCE_COLUMNS = ("source_id", "event_a_source_id", "event_b_source_id")
LICENSE_NOTES = "Cada fuente conserva sus propios términos y atribución; ver sources.toml."


class BuildRelease:
    def __init__(self, registry: Registry, run: RunContext) -> None:
        self._registry = registry
        self._run = run

    def run(self, release: str) -> ReleaseManifest:
        tables = self._registry.resolve(TableStore)
        silver_parts_by_dataset = {
            dataset_id: parts for dataset_id in PUBLISHABLE_DATASETS if (parts := tables.list(silver_path(dataset_id)))
        }
        if not silver_parts_by_dataset.keys() - {TRANSFORMATIONS}:
            raise NothingToProcessError("No hay datos en silver. Ejecuta `process` primero.")

        input_fingerprints = [part.sha256 for parts in silver_parts_by_dataset.values() for part in parts]
        lineage = LineageRecorder(self._registry, self._run)
        pending = lineage.start("build_release", {"release": release}, input_fingerprints)

        publisher = self._registry.resolve(Publisher)
        staged = publisher.stage(release)
        try:
            entries = tuple(
                self._publish_dataset(tables, staged, dataset_id, parts)
                for dataset_id, parts in silver_parts_by_dataset.items()
            )
            manifest = ReleaseManifest(
                release=release,
                created_at=self._registry.resolve(Clock).now(),
                pipeline_version=self._run.pipeline_version,
                schema_version=SCHEMA_VERSION,
                datasets=entries,
            )
            publisher.commit(staged, manifest, {"DATA_DICTIONARY.md": render_data_dictionary(silver_parts_by_dataset)})
        except BaseException:
            publisher.abort(staged)
            raise
        lineage.finish(pending, [entry.sha256 for entry in entries], f"release {release}")
        return manifest

    def _publish_dataset(
        self, tables: TableStore, staged: StagedRelease, dataset_id: str, parts: list[TableRef]
    ) -> DatasetEntry:
        rows = list(self._read_all(tables, parts))
        report = self._registry.resolve(Validator).validate(dataset_id, rows)
        if not report.passed:
            raise ValidationFailedError(report)
        gold = tables.write(f"{staged.staging_location}/{dataset_id}", rows)
        source_ids = sorted({str(row[column]) for row in rows for column in SOURCE_COLUMNS if row.get(column)})
        return DatasetEntry(
            dataset_id=dataset_id,
            path=gold.location.removeprefix(f"{staged.staging_location}/"),
            format="parquet",
            sha256=gold.sha256,
            source_ids=tuple(source_ids),
            row_count=gold.row_count,
            compression="zstd",
            license_notes=LICENSE_NOTES,
        )

    @staticmethod
    def _read_all(tables: TableStore, parts: list[TableRef]) -> Iterator[Mapping[str, Any]]:
        for part in parts:
            yield from tables.read(part)
