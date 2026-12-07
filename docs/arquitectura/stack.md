# Stack tecnológico

Stack conservador y centrado en Python. Cada tecnología queda **encapsulada en un plugin**: cambiarla
no afecta al core.

| Capa | Tecnología | Vive en | Por qué |
|---|---|---|---|
| Lenguaje | Python 3.12+ | todo | Ecosistema accesible para ingeniería de datos y ciencia |
| Entorno y dependencias | `uv` (workspace) | raíz | Reproducible y rápido; un paquete por plugin |
| Contratos de dominio | `dataclasses` + `typing.Protocol` | core | Sin dependencias |
| Configuración | TOML (`tomllib`) | core | Stdlib ([ADR 0003](decisiones/0003-configuracion-toml.md)) |
| HTTP | `httpx` | `http-httpx` | Timeouts y reintentos explícitos |
| Dataframes | Polars | `tables-polars` | Transformaciones columnares eficientes |
| Intercambio columnar | PyArrow | `tables-polars` | Arrow y Parquet |
| Formato | Parquet + Zstandard | `tables-polars` | Datasets analíticos compactos |
| Geoespacial | GeoParquet, Shapely, GeoPandas (según necesidad) | futuro `geo-*` | Geometrías estandarizadas |
| Índice espacial | H3, opcional | futuro plugin | Agrupación; no sustituye la geometría de origen |
| Consultas | DuckDB | `query-duckdb` | SQL local sobre Parquet |
| Validación | Pandera | `validation-pandera` | Reglas tabulares |
| CLI | Typer | `packages/cli` | Comandos locales simples |
| Arquitectura | import-linter | dev | Hace cumplir las fronteras entre paquetes |
| Tests | pytest | dev | Corrección y contratos |
| Documentación | MkDocs Material | grupo `docs` | Docs-as-code modular. Su fin de vida es el 2027-05-05; el sucesor, Zensical, lee el mismo `mkdocs.yml`. |
| Automatización | GitHub Actions, opcional | `.github/` | Checks e ingesta programada acotada |

## Tecnologías aplazadas a propósito

FastAPI, Angular, DuckDB-WASM, MapLibre GL JS, Deck.gl, Apache ECharts, servidor MCP, Redis,
brokers de mensajes, Kubernetes, bases de datos siempre encendidas y almacenamiento en la nube.

Cuando una de ellas esté justificada por una necesidad demostrada, entra como **plugin** (salida)
o como **adaptador de entrada** (API o MCP, igual que la CLI), sin modificar el core.
