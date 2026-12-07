# Arquitectura: visión general

HazardCommons combina dos patrones:

- **Hexagonal (puertos y adaptadores):** el dominio define *qué necesita* (puertos) y no *cómo se hace*.
- **Microkernel:** un kernel mínimo descubre plugins instalados y los enlaza a los puertos.

El resultado es un core que **no sabe qué tecnología se le va a conectar**. httpx, Polars, DuckDB,
Pandera, Typer o un futuro servidor MCP son piezas intercambiables.

## Mapa de dependencias

```text
              Adaptadores de ENTRADA (quién llama al core)
              ┌───────────────┐   ┌───────────────┐   ┌───────────────┐
              │ CLI (Typer)   │   │ API* (futuro) │   │ MCP* (futuro) │
              └───────┬───────┘   └───────┬───────┘   └───────┬───────┘
                      └───────────────┬───┴───────────────────┘
                                      ▼
╔═══════════════════════════ hazardcommons-core (solo stdlib) ═══════════════════════════╗
║  application   IngestSource · ProcessSource · BuildRelease                            ║
║      │                                                                                 ║
║  kernel        Kernel · Registry · PluginContext · descubrimiento por entry points    ║
║      │                                                                                 ║
║  config        hazardcommons.toml · sources.toml (tomllib)                            ║
║      │                                                                                 ║
║  ports         HttpClient · SourceConnector · ArtifactStore · TableStore · Validator  ║
║      │         EventMatcher · Publisher · QueryEngine · SourceCatalog · Clock         ║
║  domain        Source · SourceRecord · PhysicalEvent · ImpactRecord · Measured ...    ║
╚════════════════════════════════════════▲═══════════════════════════════════════════════╝
                                         │ implementan puertos (registrados vía entry points)
   ┌──────────────┬──────────────┬───────┴──────┬──────────────┬──────────────┬──────────────┐
   │connector-usgs│ http-httpx   │ storage-fs   │ tables-polars│ query-duckdb │ validation-  │
   │              │              │              │              │              │ pandera      │
   └──────────────┴──────────────┴──────────────┴──────────────┴──────────────┴──────────────┘
              Adaptadores de SALIDA (lo que el core usa)
```

Las flechas apuntan **siempre hacia el core**. El core nunca importa un plugin. Esto lo verifican
automáticamente `uv run lint-imports` y `tests/architecture/`.

## Flujo de datos (bronze → silver → gold)

```text
PROVEEDORES OFICIALES (USGS, GDACS, NOAA, INEC, IG-EPN…)
        │  SourceConnector.fetch  +  HttpClient
        ▼
BRONZE   ArtifactStore      bytes originales o solo metadatos · SHA-256 · registro de recuperación
        │  SourceConnector.parse
        ▼
SILVER   TableStore         esquemas comunes · UTC · unidades explícitas · procedencia · Validator
        │  BuildRelease  +  Publisher
        ▼
GOLD     Parquet versionado · manifest.json · diccionario · checksums
        │
        ▼
QueryEngine (DuckDB) · exportaciones · análisis reproducible
```

## Reglas de diseño

1. **El core tiene `dependencies = []`.** Lo comprueba un test.
2. **Los plugins no se importan entre sí.** Se comunican solo a través de puertos.
3. **Los casos de uso orquestan puertos.** Nunca llaman a una librería concreta.
4. **Los adaptadores de entrada (CLI, API, MCP) no tienen lógica de negocio.**
5. **Un puerto nuevo es una decisión de arquitectura.** Requiere un ADR.

Más detalle: [Core](core.md) · [Puertos](puertos.md) · [Plugins](plugins.md).
