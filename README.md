# HazardCommons

> Infraestructura abierta para descubrir, preservar, explorar y reutilizar datos autorizados de amenazas naturales e impactos de desastres.

[![tests](https://github.com/joaoelian204/HazardCommons/actions/workflows/tests.yml/badge.svg)](https://github.com/joaoelian204/HazardCommons/actions/workflows/tests.yml)
[![Licencia: Apache-2.0](https://img.shields.io/badge/c%C3%B3digo-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](pyproject.toml)
[![Datos: atribución por fuente](https://img.shields.io/badge/datos-licencia%20por%20fuente-informational.svg)](docs/comunidad/licencias.md)

**Estado:** fases 1, 2 y 3 funcionales (ver [PROGRESO](PROGRESO/README.md)) · **Código:** Apache-2.0 · **Datos:** licencia por fuente

HazardCommons es una capa de integración independiente. **No** produce observaciones oficiales,
**no** emite alertas y **no** predice desastres. Recoge material público donde está permitido,
conserva la referencia al registro original, documenta cada transformación y publica datasets
reproducibles.

> ⚠️ No usar como única fuente para decisiones de emergencia. Consulta siempre a las autoridades oficiales.

## Arquitectura en una línea

Un **core agnóstico** (solo la biblioteca estándar de Python) define el dominio y unos **puertos**.
Toda tecnología (httpx, Polars, DuckDB, Pandera, Typer…) es un **plugin** que se acopla o desacopla
con una línea de configuración.

```text
              ┌─────────────── CLI (Typer) ────────────────┐
              ▼                                            │
   ┌──────────────────────── hazardcommons-core ───────────┴─────────┐
   │ application ─► kernel ─► config ─► ports ─► domain               │
   └─────▲─────────▲──────────▲──────────▲──────────▲─────────────────┘
         │         │          │          │          │   (implementan puertos)
   connector-usgs  http-httpx  storage-fs  tables-polars  query-duckdb  validation-pandera
```

## Inicio rápido

```bash
uv sync
uv run pytest
uv run lint-imports
uv run hazardcommons plugins list
uv run hazardcommons sources validate
```

Con Docker (pipeline completo contra USGS):

```bash
docker compose build
docker compose run --rm demo      # fase 1
docker compose run --rm ecuador   # fase 2: piloto Ecuador + emparejamiento
docker compose run --rm research  # fase 3: consultas reproducibles y citas
docker compose run --rm multiamenaza  # El Niño, lluvia, caudal, GDACS y sismos de Ecuador
```

Estado actual y pendientes: [PROGRESO/README.md](PROGRESO/README.md).

Documentación navegable:

```bash
uv run --group docs mkdocs serve
```

## Estructura

```text
hazardcommons/
├── packages/
│   ├── core/          # hazardcommons-core: dominio, puertos, kernel, casos de uso (0 dependencias)
│   └── cli/           # hazardcommons-cli: adaptador de entrada (Typer)
├── plugins/           # Cada carpeta = un paquete independiente y reemplazable
│   ├── storage-filesystem/   (ArtifactStore, implementado)
│   ├── connector-usgs/       (conector, esqueleto)
│   ├── http-httpx/           (HttpClient, esqueleto)
│   ├── tables-polars/        (TableStore, esqueleto)
│   ├── query-duckdb/         (QueryEngine, esqueleto)
│   └── validation-pandera/   (Validator, esqueleto)
├── config/            # sources.toml (registro de fuentes), pipeline.toml
├── docs/              # Documentación modular (MkDocs)
├── tests/             # unit · contracts · plugins · integration · architecture
├── data/              # Local, fuera de Git
├── hazardcommons.toml # Qué plugins se acoplan y con qué ajustes
└── pyproject.toml     # Workspace uv + contratos de import-linter
```

## Documentación

| Tema | Dónde |
|---|---|
| ¿Es viable? Riesgos | [docs/viabilidad.md](docs/viabilidad.md) |
| Principios y alcance | [docs/vision/](docs/vision/principios.md) |
| Core, puertos y plugins | [docs/arquitectura/](docs/arquitectura/vision-general.md) |
| Política de datos y procedencia | [docs/datos/](docs/datos/politica.md) |
| Fuentes y onboarding | [docs/fuentes/](docs/fuentes/registro.md) |
| Pipeline, calidad y publicación | [docs/pipeline/](docs/pipeline/etapas.md) |
| Contribuir | [docs/comunidad/contribuir.md](docs/comunidad/contribuir.md) |

## Comunidad

- [Guía de contribución](CONTRIBUTING.md) · [Código de conducta](CODE_OF_CONDUCT.md) · [Seguridad](SECURITY.md)
- [Changelog](CHANGELOG.md) · [Cómo citar](CITATION.cff)
- Código bajo [Apache-2.0](LICENSE). Los datos de terceros **no** heredan esa licencia: cada fuente conserva sus
  términos y su atribución ([NOTICE](NOTICE)).

## Compromiso

Preferimos un dataset pequeño que se pueda rastrear, explicar y reproducir a uno grande que no.
Preferimos un `NULL` honesto a un número inventado.
