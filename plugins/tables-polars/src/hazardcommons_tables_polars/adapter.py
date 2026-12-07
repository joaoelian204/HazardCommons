"""Tablas Parquet con Polars: escritura atómica (temporal + rename), particiones Hive `clave=valor` y checksum del archivo final."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path
from typing import Any

import polars as pl

from hazardcommons_core.ports import TableRef

PART_FILE_NAME = "part-000.parquet"


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _partition_from_path(relative_dir: Path) -> dict[str, str]:
    return dict(segment.split("=", 1) for segment in relative_dir.parts if "=" in segment)


class PolarsParquetTableStore:
    def __init__(self, *, root: Path, compression: str) -> None:
        self._root = Path(root)
        self._compression = compression

    def write(
        self,
        dataset_id: str,
        rows: Iterable[Mapping[str, Any]],
        *,
        partition: Mapping[str, str] | None = None,
    ) -> TableRef:
        partition = dict(partition or {})
        partition_dir = "/".join(f"{key}={value}" for key, value in partition.items())
        location = "/".join(part for part in (dataset_id, partition_dir, PART_FILE_NAME) if part)
        target = self._root / location
        target.parent.mkdir(parents=True, exist_ok=True)

        frame = pl.DataFrame(list(rows), infer_schema_length=None)
        temporary = target.with_name(f".{target.name}.tmp")
        frame.write_parquet(temporary, compression=self._compression)
        temporary.replace(target)
        return TableRef(dataset_id, location, _file_sha256(target), frame.height, partition)

    def read(self, ref: TableRef) -> Iterator[Mapping[str, Any]]:
        yield from pl.read_parquet(self._root / ref.location).iter_rows(named=True)

    def list(self, dataset_id: str) -> list[TableRef]:
        dataset_dir = self._root / dataset_id
        return [
            TableRef(
                dataset_id=dataset_id,
                location=part.relative_to(self._root).as_posix(),
                sha256=_file_sha256(part),
                row_count=pl.scan_parquet(part).select(pl.len()).collect().item(),
                partition=_partition_from_path(part.parent.relative_to(dataset_dir)),
            )
            for part in sorted(dataset_dir.rglob("*.parquet"))
        ]
