# HazardCommons

> Infraestructura abierta para descubrir, preservar, explorar y reutilizar datos autorizados de amenazas naturales e
> impactos de desastres, con procedencia verificable.

[![CI](https://github.com/joaoelian204/HazardCommons/actions/workflows/tests.yml/badge.svg)](https://github.com/joaoelian204/HazardCommons/actions/workflows/tests.yml)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Apache-2.0](https://img.shields.io/badge/C%C3%B3digo-Apache--2.0-blue.svg)](LICENSE)
[![Datos](https://img.shields.io/badge/Datos-t%C3%A9rminos%20por%20fuente-informational.svg)](docs/comunidad/licencias.md)

HazardCommons integra catálogos y productos de distintas instituciones en un flujo local y reproducible. Conserva los
identificadores y referencias de origen, registra las transformaciones y deja visibles las limitaciones de cada fuente.

**No** es un organismo oficial, un sistema de alerta temprana ni un servicio de predicción. No uses sus resultados como
única fuente para decisiones de emergencia; consulta siempre a las autoridades competentes.

## Estado del proyecto

El proyecto está en desarrollo temprano (`0.x`). El foco actual es un piloto de cobertura nacional de Ecuador y el
desarrollo de herramientas locales. Las fuentes y sus restricciones se mantienen en [`config/sources.toml`](config/sources.toml).
Que una fuente tenga conector no significa que sus datos puedan redistribuirse: los términos, la atribución y el estado
de revisión se evalúan por separado. Consulta [licencias y atribución](docs/comunidad/licencias.md) antes de compartir
datos generados.

## Capacidades

| Dominio | Fuentes o funciones |
|---|---|
| Sismos | USGS y EMSC; emparejamiento espacio-temporal con candidatos sujetos a revisión humana |
| Informes e impactos | Índice de informes de situación de la SNGR y extracción trazable de cifras desde PDF |
| Clima e hidrología | ONI del pipeline y RONI del tablero (NOAA CPC); precipitación y caudal modelados de Open-Meteo/GloFAS |
| Territorio | Unidades cantonales del Ministerio de Gobierno del Ecuador |
| Desastres | Eventos de gran escala de GDACS |
| Investigación | Tablas Parquet, consultas SQL locales con DuckDB, comparación de releases y citas reproducibles |

Las observaciones modeladas se identifican como tales. Las cifras extraídas de informes conservan su evidencia y quedan
pendientes de revisión humana; no se convierten automáticamente en observaciones canónicas. Revisa
[limitaciones conocidas](docs/limitaciones.md) y el [registro de fuentes](docs/fuentes/registro.md) antes de interpretar
los resultados.

## Tablero climático de Ecuador — 2026

<!-- climate-dashboard:start -->
**Primera actualización pendiente.** El flujo semanal/manual consulta las fuentes y propone los resultados mediante un
PR borrador; no modifica `main` automáticamente. No se muestran cifras hasta completar la consulta nacional y validar
su cobertura.
<!-- climate-dashboard:end -->

Método, fuentes y límites: [informe de investigación](reports/Datos del Niño Ecuador 2026.md).

## Inicio rápido

Requisitos: Python 3.12 o posterior y [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/joaoelian204/HazardCommons.git
cd HazardCommons
uv sync
uv run hazardcommons --help
uv run hazardcommons plugins list
uv run hazardcommons sources validate
```

Ejecuta las pruebas locales y los controles de arquitectura:

```bash
uv run pytest
uv run lint-imports
uv run ruff check .
uv run ruff format --check .
```

### Ejecutar un piloto con Docker

El servicio `multiamenaza` recupera datos de las fuentes habilitadas y necesita conexión a internet. El procesamiento
puede tardar y está sujeto a los límites y términos de cada proveedor.

```bash
docker compose build
docker compose run --rm multiamenaza
```

Para consultar un dataset local con SQL:

```bash
uv run hazardcommons query "SELECT * FROM physical_events LIMIT 10"
uv run hazardcommons query --file research/consultas/01_eventos_por_fuente.sql
```

El resultado depende de haber recuperado y procesado previamente las fuentes que alimentan la vista. Consulta la
[guía de flujo reproducible](docs/investigacion/flujo.md) y el [script del piloto nacional](scripts/ecuador-multihazard.sh)
para configurar una ejecución completa.

## Arquitectura

El core de dominio se mantiene independiente de tecnologías externas. Define puertos y casos de uso; los plugins
intercambiables conectan fuentes, almacenamiento, validación, consultas y extracción documental.

```text
CLI ──► casos de uso ──► core agnóstico
                            ▲
                            │ puertos
       conectores · HTTP · almacenamiento · tablas · validación · consultas
```

```text
packages/
  core/                 Dominio, puertos y casos de uso
  cli/                  Interfaz de línea de comandos
plugins/
  connector-*/          Adaptadores de fuentes
  extraction-pypdf/     Texto de PDF por página
  http-httpx/           Cliente HTTP
  matching-spatiotemporal/
  query-duckdb/
  storage-filesystem/
  tables-polars/
  validation-pandera/
config/                 Registro de fuentes y parámetros del pipeline
docs/                   Arquitectura, datos, operación e investigación
research/consultas/     Consultas SQL versionadas
tests/                  Pruebas unitarias, plugins, integración y arquitectura
```

## Documentación y comunidad

- [Documentación del proyecto](docs/index.md)
- [Guía de contribución](CONTRIBUTING.md) · [Código de conducta](CODE_OF_CONDUCT.md)
- [Política de seguridad](SECURITY.md) · [Gobernanza](docs/comunidad/gobernanza.md)
- [Changelog](CHANGELOG.md) · [Cómo citar](CITATION.cff)

El **código** se distribuye bajo [Apache-2.0](LICENSE). Los datos de terceros conservan las licencias y atribuciones de
sus fuentes originales; consulta [`NOTICE`](NOTICE) y la [política de datos](docs/comunidad/licencias.md).

## Contribuir

Se agradecen reportes de errores, revisiones de fuentes, mejoras de documentación y código. Antes de abrir un pull
request, lee [`CONTRIBUTING.md`](CONTRIBUTING.md), usa la plantilla del repositorio y ejecuta los controles de calidad
indicados arriba. Para informar una vulnerabilidad, sigue la vía privada descrita en [`SECURITY.md`](SECURITY.md), no
abras un issue público.

---

Preferimos un dataset pequeño que se pueda rastrear, explicar y reproducir a uno grande que no. Preferimos un `NULL`
honesto a un número inventado.
