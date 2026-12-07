# Desarrollo local

## Requisitos

- Python 3.12 o superior.
- Git.
- [`uv`](https://docs.astral.sh/uv/).
- Espacio en disco para los datasets que proceses.

## Instalar

```bash
git clone https://github.com/joaoelian204/HazardCommons
cd HazardCommons
uv sync
```


## Comandos del día a día

| Tarea | Comando |
|---|---|
| Tests | `uv run pytest` |
| Contratos de arquitectura | `uv run lint-imports` |
| Plugins acoplados | `uv run hazardcommons plugins list` |
| Validar registro de fuentes | `uv run hazardcommons sources validate` |
| Ingerir una fuente | `uv run hazardcommons ingest usgs-earthquakes` |
| Documentación en vivo | `uv run --group docs mkdocs serve` |
| Tests en vivo (opt-in) | `uv run pytest -m live` |

`process`, `build` y `catalog show` existen como comandos, pero responden "pendiente" hasta la
fase 1. No se documenta un comando como disponible hasta que esté implementado y probado.

## Trabajar con el workspace

| Quiero… | Comando |
|---|---|
| Probar solo el core, aislado | `uv run --package hazardcommons-core pytest tests/unit` |
| Añadir una dependencia a un plugin | `uv add --package hazardcommons-tables-polars <paquete>` |
| Crear un plugin nuevo | Copiar `plugins/query-duckdb/` como plantilla y seguir [Plugins](../arquitectura/plugins.md) |

## Uso responsable de recursos

Descargas incrementales, una fuente o rango a la vez, streaming de respuestas grandes, sin cargar
datasets completos en memoria sin necesidad, particiones solo cuando ayudan a las cargas reales,
y muestras pequeñas para empezar rápido.
