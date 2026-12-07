# Hasta dónde llegué (2026-12-07, fases 1, 2 y 3)

## Estado verificado

| Verificación | Resultado |
|---|---|
| `uv run pytest` | 132 tests pasan, sin red |
| `uv run lint-imports` | 3/3 contratos (core agnóstico, plugins independientes, capas del core) |
| `uv run ruff check .` / `ruff format` | Limpio |
| `docker compose run --rm demo` | Fase 1: USGS → bronze → silver → gold → DuckDB |
| `docker compose run --rm ecuador` | Fase 2: USGS + EMSC en Ecuador (30 días) → 4 pares `probable` (entre 5 y 16 km, menos de 2 s) |
| `docker compose run --rm research` | Fase 3: 5 consultas versionadas + citas; la de correcciones se omite con aviso si la fuente no corrigió nada |

## Cómo ejecutarlo

```bash
docker compose build
docker compose run --rm demo       # fase 1
docker compose run --rm ecuador    # fase 2: piloto Ecuador con emparejamiento
docker compose run --rm research   # fase 3: consultas reproducibles y citas
docker compose run --rm hazardcommons query "SELECT * FROM match_candidates"
```

Local: `PATH="$PWD/.venv/bin:$PATH" bash scripts/ecuador-pilot.sh` (acepta las variables `DAYS` y `RELEASE`).

## Fase 1 (sesión anterior)
Conector USGS, cliente HTTP con reintentos, Parquet atómico, validación Pandera, publicación inmutable con `latest`,
consultas DuckDB, CLI, Docker. Detalle en `docs/arquitectura/plugins.md`.

## Fase 2 (esta sesión)

**Core** (sigue con cero dependencias)
- **Trazabilidad** (`application/lineage.py`): `process`, `match` y `build` escriben en `silver/transformations`
  los parámetros y las huellas SHA-256 de entradas y salidas. Se publica en la release.
- **Emparejamiento** (`application/matching.py` + puerto `EventMatcher`): lee silver de todas las fuentes y escribe
  `silver/event-match-candidates`. Exige al menos 2 fuentes.
- Contratos nuevos: `event-match-candidates` y `transformations`; diccionario de datos multi-dataset.
- `build` publica todos los datasets disponibles (eventos obligatorio; candidatos y transformaciones opcionales).
- `pipeline.toml` ya se lee desde `hazardcommons.toml` (`[core].pipeline`).
- `FetchRequest` interpreta en UTC las fechas sin zona horaria (corregido un error real de la CLI).

**Plugins nuevos**
| Plugin | Qué hace |
|---|---|
| `connector-fdsn` | Conector genérico FDSN `text`: cualquier agencia que siga el estándar se añade **solo con configuración**. Activo para EMSC. |
| `matching-spatiotemporal` | Bisección O(n log n), haversine, puntuación 0-1. `probable` solo si supera el umbral y no hay ambigüedad; nunca `confirmed`. |

**Piloto Ecuador**: `[pilots.ecuador]` en `pipeline.toml` (rectángulo, **no** es asignación administrativa),
`ingest --pilot ecuador`, `scripts/ecuador-pilot.sh`, servicio `ecuador` en Docker.
EMSC redistribuye soluciones del **IG-EPN** (`Author = QUI`), que se preservan en `source_specific_attributes`.

## Fase 3 (esta sesión)

| Comando | Qué hace |
|---|---|
| `changes <fuente>` | Historial de correcciones publicadas por la fuente entre recuperaciones (atribuidas a la fuente) |
| `diff r1 r2` | Registros añadidos, eliminados y campos modificados entre releases |
| `cite [--format bibtex]` | Citas solo con metadatos verificados; marca como pendiente lo que falta |
| `review <candidato>` | Confirmación o rechazo humano, con quién y por qué (solo agregado) |
| `query --file x.sql` | Consultas versionadas; errores de SQL con mensaje claro (`QueryError`) |

Además: módulo compartido `application/artifacts.py`, comparación genérica en `application/diffing.py`,
`Publisher` lee cualquier release, DuckDB en UTC, CLI separada en `session.py` y `research.py`,
consultas en `research/consultas/` y servicio `research` en Docker. Guía: `docs/investigacion/flujo.md`.

## Pendiente (en orden recomendado)

1. **Legal**: confirmar términos, atribución y redistribución de USGS y EMSC y pasarlas a `active`. Hasta entonces no se publican releases fuera de tu máquina.
2. **Calibrar umbrales** (`60 s / 100 km / 0.7`) con un sismólogo; hoy son exploratorios.
3. **Vínculos canónicos**: generar `event_source_links` a partir de las revisiones confirmadas (la revisión humana ya existe).
4. **Asignación administrativa** (INEC: provincias y cantones con versión de límites) en lugar del rectángulo.
5. **IG-EPN directo**: evaluar su acceso oficial. Si expone FDSN, basta con configurarlo en `connector-fdsn`.
6. Tests de contrato reutilizables para `TableStore`, `Validator`, `Publisher`, `HttpClient` y `EventMatcher`.
7. Streaming de artefactos grandes, test en vivo opt-in y acciones de CI fijadas a un SHA.
8. Fase 4 (opcional): interfaz de catálogo y búsqueda, y servidor MCP como adaptador de entrada, igual que la CLI.
9. **Subir el repositorio a GitHub**: los commits están listos en local; falta crear el repositorio `HazardCommons` (ver la conversación).

## Decisiones a revisar
- `raw_retention = "allowed"` en USGS y EMSC cubre solo la copia local de trabajo.
- El formato FDSN `text` no trae el tipo de evento: se asume sismo y queda marcado `event_type_assumed`.
- La taxonomía `geo.earthquake` es provisional.
