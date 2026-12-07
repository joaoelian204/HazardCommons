# Hasta dónde llegué (2026-12-07, fases 1-3 + multiamenaza + cobertura nacional de Ecuador)

## Estado verificado

| Verificación | Resultado |
|---|---|
| `uv run pytest` | 228 tests pasan, sin red |
| `uv run lint-imports` | 3/3 contratos (core agnóstico, plugins independientes, capas del core) |
| `uv run ruff check .` / `ruff format` | Limpio |
| `uv run --locked --group docs mkdocs build --strict` | Correcto; quedan avisos de enlaces en la referencia archivada |
| `uv run hazardcommons sources validate` | 0 bloqueos para `open-meteo-precipitation` |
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

## Multiamenaza: El Niño, lluvia, caudal y desastres (esta sesión)

| Fuente | Qué aporta | Estado |
|---|---|---|
| NOAA CPC (ONI) | Índice El Niño / La Niña 1950–hoy | ✅ `connector-noaa-cpc` |
| Open-Meteo Historical | Lluvia diaria **modelada** (reanálisis) por lugar | ✅ `connector-open-meteo` |
| Open-Meteo Flood (GloFAS) | Caudal diario **modelado** | ✅, inútil para ríos pequeños (Manta, Burro) |
| GDACS | Desastres de gran escala por país | ✅ `connector-gdacs`; sin inundaciones de Ecuador |
| NASA Global Landslide Catalog | Deslizamientos | ❌ API responde 404 |

Nuevo en el core: entidad `SeriesObservation`, enrutamiento de entidades a su dataset (`series-observations`),
fases ENSO derivadas (`hazardcommons enso`, regla NOAA ±0.5 °C × 5 trimestres, intensidad por convención no oficial).
Corrección: `tables-polars` escribe con los tipos del contrato (las columnas vacías ya no rompen las consultas).

### Verificación con un caso real: San Vicente y Manta, diciembre 2026

- **ONI SON-2026 = +2.73 °C**: El Niño muy fuerte, 6 trimestres seguidos.
- Lluvia oct+nov (modelo): **Manta 548 mm** frente a 5–35 mm en 2016–2025; **San Vicente 573 mm** frente a 7–80 mm.
- Ni las fuentes globales ni GDACS registran **inundaciones locales**: el impacto solo lo publica la SNGR.

## Cobertura nacional de Ecuador con fuentes dinámicas (esta sesión)

| Fuente | Cobertura | Actualización | Plugin |
|---|---|---|---|
| **SNGR**: informes de situación (API REST oficial) | 24/24 provincias, informes cantonales | Varias veces al día | `connector-sngr` |
| **Open-Meteo**: lluvia y caudal | **222/222 cantones** + 12 ciudades | Diaria | `connector-open-meteo` + `locations_file` |
| **Ministerio de Gobierno**: cartografía cantonal (CC-BY, DPA 2024) | 222 cantones + 2 unidades especiales | Referencia (cambia rara vez) | `connector-ec-dpa` |

- `connector-sngr`: indexa 1,550 documentos oficiales desde agosto. Normaliza el territorio a las 24 provincias y su alcance
  (nacional/provincial/local) y **marca** las inconsistencias de la fuente (66 PDF compartidos, 22 números y 36 territorios
  que no coinciden). Encuentra los dos informes de **San Vicente** del 5 y 6 de diciembre.
- `connector-ec-dpa`: shapefile oficial leído con la stdlib, UTM 17S → WGS84 (Snyder) y punto garantizado dentro del
  polígono. El área total calculada (257,216 km²) coincide con la de Ecuador en menos del 1 %.
- `hazardcommons locations export` genera `config/locations/ec-cantones.json`.
- Consultas nuevas: `11_lluvia_por_canton.sql` y `12_provincias_lluvia_e_informes.sql`.
- Evaluadas y descartadas por ahora: **IG-EPN** (responde 403 a peticiones automatizadas; sus soluciones llegan vía EMSC),
  **INAMHI** (sin API; en datos abiertos solo hay series mensuales hasta 2021), y el portal **datosabiertos.gob.ec**
  (CKAN funciona, pero sus datasets de riesgo son estáticos).

## Cifras oficiales de impacto de la SNGR (esta sesión)

- Puerto `DocumentTextExtractor` (plugin `extraction-pypdf`, reemplazable por OCR) y puerto `ReportFigureParser`
  (`SngrFigureParser` en `connector-sngr`): 22 indicadores controlados + eventos y cantones, formato numérico español,
  estimaciones marcadas según la propia fuente, página y evidencia por cifra.
- `hazardcommons figures extract` (por provincia, alcance y fecha; idempotente; un PDF compartido se lee una vez; los
  fallos no detienen el lote) y `hazardcommons figures review` (revisión humana de solo agregado, generalizada con la de
  emparejamientos). Datasets `reported-figures` y `figure-reviews`; consulta `13_cifras_oficiales_por_informe.sql`.
- En vivo: **565 cifras de 52 informes** (Manabí y nacionales). San Vicente: **3 fallecidos, 9.302 personas y 6.785
  viviendas afectadas** (estimaciones preliminares). Nacional: de 82.672 afectados (1-dic) a **105.089** (5-dic) y de
  36 a **46 fallecidos**.
- DuckDB crea vistas vacías tipadas para datasets sin archivos (las consultas no fallan antes de la primera revisión).
- Hallazgos de calidad: el SitRep No. 26 de Manabí solo trae tablas por evento (cifras vacías, no inventadas); el No. 27
  declara en su título "al 01/11/2026" cuando su archivo dice 01/12/2026 (error de la fuente, visible en el corte).

### Fuente oficial encontrada: API REST de la SNGR

`https://www.gestionderiesgos.gob.ec/wp-json/wp/v2/posts?search=...` responde JSON. El SITREP del 05-12-2026
("Eventos por Lluvias con incidencia del Evento El Niño desde el 29 de agosto") enlaza **577 PDF**, entre ellos
29 informes de Manabí y **2 de San Vicente (05-12 y 05/06-12-2026)**. Contexto oficial: el CN-ERFEN declaró El Niño el
28-08-2026 y la SNGR, **Alerta Roja nacional** el 29-08-2026.

Inconsistencias de la propia fuente que el sistema debe **preservar y señalar**, no corregir:
"No. 01" y "No. 02" de San Vicente apuntan al mismo PDF; "No. 20 Manabí" abre el archivo "No-19";
un enlace "Santo Domingo No. 14" abre un PDF de Manabí.

⚠️ Seguridad: la portada de `inamhi.gob.ec` contenía un enlace a `sontogelapi.com` (posible spam inyectado). No se siguió.

## Pendiente (en orden recomendado)

> Rendimiento: una consulta por lugar en Open-Meteo (235 por variable); se puede agrupar en lotes, porque la API acepta varias coordenadas.


1. **Tablas por cantón y por evento de la SNGR**: se extraen filas por cantón cuando coinciden la sección y el
   encabezado conocido de 14 columnas; se preservan los ceros, decimales, cantón, página y evidencia. Falta ampliar
   la cobertura a otros formatos y extraer tablas detalladas por evento; filas o encabezados incompletos se omiten.
   Validado sobre el SitRep No. 14 de Manabí: 22 cantones y 308 cifras por fila.
2. **Revisar cifras**: confirmar contra el PDF las cifras clave (`figures review`) antes de usarlas en investigación.
3. **Lluvia observada**: INAMHI no tiene API pública; pedir acceso o evaluar otras redes de estaciones.
4. **Anomalía de lluvia derivada**: comparar cada mes con su climatología 1991–2020 (hoy se compara a mano con 2016–2025).
5. **Legal**: confirmar términos, atribución y redistribución de USGS y EMSC y pasarlas a `active`. Hasta entonces no se publican releases fuera de tu máquina.
6. **Calibrar umbrales** (`60 s / 100 km / 0.7`) con un sismólogo; hoy son exploratorios.
7. **Vínculos canónicos**: generar `event_source_links` a partir de las revisiones confirmadas (la revisión humana ya existe).
8. **Asignación administrativa** (INEC: provincias y cantones con versión de límites) en lugar del rectángulo.
9. **IG-EPN directo**: evaluar su acceso oficial. Si expone FDSN, basta con configurarlo en `connector-fdsn`.
10. **Tests de contrato reutilizables** para `TableStore`, `Validator`, `Publisher`, `HttpClient` y `EventMatcher`:
    implementados en `tests/contracts/` y ejecutados contra sus plugins actuales.
11. Streaming de artefactos grandes y test en vivo opt-in siguen pendientes. Las acciones de CI (`checkout` y
    `setup-uv`) ya están fijadas a SHA completos verificados en sus repositorios oficiales.
12. Fase 4 (opcional): interfaz de catálogo y búsqueda, y servidor MCP como adaptador de entrada, igual que la CLI.

## Decisiones a revisar
- `raw_retention = "allowed"` en USGS y EMSC cubre solo la copia local de trabajo.
- El formato FDSN `text` no trae el tipo de evento: se asume sismo y queda marcado `event_type_assumed`.
- La taxonomía `geo.earthquake` es provisional.

## Tablero climático de Ecuador (2026)

- Implementado en `scripts/climate_dashboard.py`: obtiene precipitación diaria ERA5 para los 222 puntos
  representativos cantonales y RONI del NOAA CPC; el README publica los 10 acumulados YTD mayores con cobertura
  visible y diferencia frente a ventanas de igual cantidad de días en 2021–2025.
- El tablero distingue índice oceánico de lluvia local, publica fecha efectiva, umbral de cobertura y atribución
  Open-Meteo/CC BY 4.0 y Copernicus. No publica cifras SNGR, no presenta lluvia modelada como observación y no emite
  alertas ni pronósticos propios.
- `tests/test_climate_dashboard.py` cubre lectura del índice, comparación, faltantes, años bisiestos y reemplazo de
  README. El flujo `climate-dashboard.yml` corre semanalmente o manualmente, espera los checks de `tests.yml` y abre
  o actualiza un PR borrador; no escribe en `main`.
- La primera actualización en vivo y la ejecución del workflow quedan pendientes de validar en Actions. El repositorio
  debe permitir a GitHub Actions crear PRs para que la publicación automatizada pueda abrir la rama de revisión.
- Se eligió ERA5 (≈25 km), no ERA5-Land: en la prueba de la API histórica de Open-Meteo, ERA5-Land devuelve `null`
  para `precipitation_sum`; ERA5 devuelve datos numéricos. Se muestran las coordenadas del centro de grilla y se advierte
  que varios cantones pueden compartir celda. La actualización en vivo aún está pendiente porque la conexión local
  recibió HTTP 429; el script falla sin sobrescribir el README.
- El tablero vuelve a configurar el conector existente solo con los 222 cantones, excluyendo ciudades del piloto. Los
  registros desconocidos sin unidad siguen siendo `unknown`; los valores presentes sí requieren unidad `mm`.
