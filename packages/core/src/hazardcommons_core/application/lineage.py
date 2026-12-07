"""Trazabilidad: cada ejecución registra una fila en `silver/transformations` con parámetros y huellas SHA-256 de entradas y salidas."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from hazardcommons_core.application.rows import to_json, transformation_row
from hazardcommons_core.domain.contracts import SCHEMA_VERSION, TRANSFORMATIONS
from hazardcommons_core.domain.releases import Transformation
from hazardcommons_core.domain.values import sha256_hex
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.clock import Clock
from hazardcommons_core.ports.connector import RunContext
from hazardcommons_core.ports.storage import TableStore
from hazardcommons_core.ports.validation import ValidationReport


def silver_path(dataset_id: str) -> str:
    return f"silver/{dataset_id}"


def summarize(report: ValidationReport) -> str:
    return f"{report.rows_checked} filas, {len(report.issues)} incidencias, {'ok' if report.passed else 'fallida'}"


@dataclass(frozen=True, slots=True)
class PendingTransformation:
    transformation_id: str
    operation_name: str
    parameters: Mapping[str, Any]
    input_fingerprints: tuple[str, ...]
    executed_at: datetime


class LineageRecorder:
    def __init__(self, registry: Registry, run: RunContext) -> None:
        self._registry = registry
        self._run = run

    def start(
        self, operation_name: str, parameters: Mapping[str, Any], input_fingerprints: Sequence[str]
    ) -> PendingTransformation:
        executed_at = self._registry.resolve(Clock).now()
        inputs = tuple(sorted(input_fingerprints))
        identity = to_json([operation_name, parameters, inputs, executed_at.isoformat(), self._run.pipeline_version])
        return PendingTransformation(
            transformation_id=sha256_hex(identity.encode())[:16],
            operation_name=operation_name,
            parameters=dict(parameters),
            input_fingerprints=inputs,
            executed_at=executed_at,
        )

    def finish(self, pending: PendingTransformation, output_fingerprints: Sequence[str], summary: str | None) -> None:
        transformation = Transformation(
            transformation_id=pending.transformation_id,
            pipeline_version=self._run.pipeline_version,
            schema_version=SCHEMA_VERSION,
            operation_name=pending.operation_name,
            executed_at=pending.executed_at,
            operation_parameters=pending.parameters,
            input_fingerprints=pending.input_fingerprints,
            output_fingerprints=tuple(output_fingerprints),
            validation_summary=summary,
        )
        self._registry.resolve(TableStore).write(
            silver_path(TRANSFORMATIONS),
            [transformation_row(transformation)],
            partition={"transformation_id": pending.transformation_id},
        )
