# Hasta dónde llegué (2026-12-06, fases 1 y 2)

## Estado verificado

| Verificación | Resultado |
|---|---|
| `uv run pytest` | 116 tests pasan, sin red |
| `uv run lint-imports` | 3/3 contratos (core agnóstico, plugins independientes, capas del core) |
| `uv run ruff check .` / `ruff format` | Limpio |
| `docker compose run --rm demo` | Fase 1: USGS → bronze → silver → gold → DuckDB |
| `docker compose run --rm ecuador` | Fase 2: USGS + EMSC en Ecuador (30 días) → 22 eventos, 4 pares `probable` (9.5 km y 0.5 s de media) |

## Cómo ejecutarlo

```bash
docker compose build
docker compose run --rm demo       # fase 1
docker compose run --rm ecuador    # fase 2: piloto Ecuador con emparejamiento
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

## Pendiente (en orden recomendado)

1. **Legal**: confirmar términos, atribución y redistribución de USGS y EMSC y pasarlas a `active`. Hasta entonces no se publican releases fuera de tu máquina.
2. **Calibrar umbrales** (`60 s / 100 km / 0.7`) con un sismólogo; hoy son exploratorios.
3. **Revisión humana**: comando para marcar un candidato como `confirmed`/`rejected` (con quién y por qué) y tabla `event_source_links`.
4. **Asignación administrativa** (INEC: provincias y cantones con versión de límites) en lugar del rectángulo.
5. **Historial de correcciones** entre recuperaciones del mismo `source_record_id`.
6. **IG-EPN directo**: evaluar su acceso oficial. Si expone FDSN, basta con configurarlo en `connector-fdsn`.
7. Tests de contrato reutilizables para `TableStore`, `Validator`, `Publisher`, `HttpClient` y `EventMatcher`.
8. Streaming de artefactos grandes, test en vivo opt-in, `LICENSE` completo y acciones de CI fijadas a un SHA.
9. Fase 3: notebooks y consultas de ejemplo, citas exportables y comparación entre releases.

## Decisiones a revisar
- `raw_retention = "allowed"` en USGS y EMSC cubre solo la copia local de trabajo.
- El formato FDSN `text` no trae el tipo de evento: se asume sismo y queda marcado `event_type_assumed`.
- La taxonomía `geo.earthquake` es provisional.
