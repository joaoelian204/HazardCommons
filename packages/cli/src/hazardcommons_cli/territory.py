"""Comandos de referencia territorial: exporta puntos por unidad (cantón) para que los conectores los consulten."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from hazardcommons_cli.session import DEFAULT_CONFIG, EXPECTED_ERRORS, ConfigPath, boot, fail
from hazardcommons_core.application import ExportReferencePoints

locations_app = typer.Typer(help="Lugares de referencia para series por territorio.", no_args_is_help=True)


@locations_app.command("export")
def export_locations(
    output: Annotated[Path, typer.Option(help="Archivo JSON de salida.")] = Path("config/locations/ec-cantones.json"),
    level: Annotated[str, typer.Option(help="Nivel territorial a exportar.")] = "canton",
    config: ConfigPath = DEFAULT_CONFIG,
) -> None:
    """Escribe un punto representativo por unidad territorial en el formato que lee connector-open-meteo."""
    kernel, _ = boot(config)
    try:
        points = ExportReferencePoints(kernel.registry).run(level)
    except EXPECTED_ERRORS as error:
        raise fail(str(error)) from error
    entries = [
        {"id": point.location_id, "name": point.name, "latitude": point.latitude, "longitude": point.longitude}
        for point in points
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    typer.echo(f"{len(entries)} lugares de nivel '{level}' escritos en {output}")
