"""Arranque compartido por todos los comandos: configuración, kernel, contexto de ejecución y salida de errores esperados."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

import typer

from hazardcommons_core.application import (
    InvalidReviewError,
    NothingToProcessError,
    SourceNotIngestibleError,
    ValidationFailedError,
)
from hazardcommons_core.config import KernelConfig
from hazardcommons_core.kernel import Kernel, KernelError
from hazardcommons_core.ports import (
    HttpStatusError,
    ReleaseExistsError,
    ReleaseNotFoundError,
    RunContext,
    SourceSchemaError,
)

ConfigPath = Annotated[Path, typer.Option("--config", "-c", help="Archivo de configuración.")]
DEFAULT_CONFIG = Path("hazardcommons.toml")
EXPECTED_ERRORS = (
    KernelError,
    SourceNotIngestibleError,
    NothingToProcessError,
    ValidationFailedError,
    ReleaseExistsError,
    ReleaseNotFoundError,
    InvalidReviewError,
    HttpStatusError,
    SourceSchemaError,
)


def fail(message: str) -> typer.Exit:
    typer.secho(message, fg=typer.colors.RED, err=True)
    return typer.Exit(1)


def boot(config_path: Path) -> tuple[Kernel, RunContext]:
    config = KernelConfig.from_toml(config_path)
    try:
        kernel = Kernel.boot(config)
    except KernelError as error:
        raise fail(str(error)) from error
    return kernel, RunContext(config.pipeline_version, config.schema_version)


def pipeline_section(config_path: Path, *keys: str) -> dict[str, Any]:
    section: Any = KernelConfig.from_toml(config_path).pipeline
    for key in keys:
        section = section.get(key) if isinstance(section, dict) else None
    if not isinstance(section, dict):
        raise fail(f"Falta la sección [{'.'.join(keys)}] en la configuración del pipeline.")
    return section
