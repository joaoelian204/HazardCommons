# Catálogo de puertos

Un **puerto** es un `typing.Protocol` en `hazardcommons_core.ports`. Un plugin lo satisface
enlazando una fábrica con `ctx.bind(Puerto, fabrica)`.

| Puerto | Responsabilidad | Plugin por defecto | Contrato de test |
|---|---|---|---|
| `SourceConnector` | `fetch` → `parse` → `normalize` de una fuente | `connector-usgs` | pendiente |
| `HttpClient` | GET con timeouts, reintentos acotados y límites | `http-httpx` | `tests/contracts/http_client.py` |
| `ArtifactStore` | Bronze inmutable, solo metadatos si no hay permiso | `storage-filesystem` | `tests/contracts/artifact_store.py` |
| `TableStore` | Tablas silver/gold (Parquet) con escritura atómica | `tables-polars` | `tests/contracts/table_store.py` |
| `Validator` | Reglas tabulares → `ValidationReport` | `validation-pandera` | `tests/contracts/validator.py` |
| `EventMatcher` | Propone candidatos de emparejamiento, nunca fusiona | `matching-spatiotemporal` | `tests/contracts/event_matcher.py` |
| `Publisher` | `stage` → `commit` / `abort` de releases inmutables, y lectura de releases publicadas | `storage-filesystem` | `tests/contracts/publisher.py` |
| `QueryEngine` | SQL local sobre datasets publicados (errores como `QueryError`) | `query-duckdb` | pendiente |
| `SourceCatalog` | Acceso al registro de fuentes | core (`sources.toml`) | — |
| `Clock` | Instante UTC inyectable | core (`SystemClock`) | — |
| `DocumentTextExtractor` | Texto de documentos por página | `extraction-pypdf` | `tests/integration/test_report_figures_workflow.py` |
| `ReportFigureParser` | Cifras documentales con vocabulario y alcance territorial por fila cuando la fuente lo identifica | `connector-sngr` | `tests/plugins/test_sngr_figures.py` |

## Conectores: un puerto, muchas instancias

`SourceConnector` es el único puerto con varias implementaciones activas a la vez, una por
`source_id`. Se registran con `ctx.add_connector(source_id, fabrica)` y se obtienen con
`registry.connector(source_id)`.

Las tres etapas de un conector son funciones separadas y testeables con fixtures:

```text
fetch(request, http, clock) -> Iterator[SourceArtifact]   red → bronze
parse(artifact)             -> Iterator[SourceRecord]     bronze → registro de fuente
normalize(record)           -> Iterator[PhysicalEvent | ImpactRecord]
```

Un conector **no importa ninguna librería HTTP**: recibe `HttpClient` por parámetro.

## Tests de contrato

Cada puerto con más de una implementación posible debe tener una clase de contrato reutilizable
en `tests/contracts/`. La suite aplica esos contratos a los adaptadores actuales; un plugin nuevo puede
heredar la clase correspondiente y definir el fixture:

```python
class TestMiStore(ArtifactStoreContract):
    @pytest.fixture
    def store(self, tmp_path):
        return MiStore(tmp_path)
```

Si pasa el contrato, se puede intercambiar con el plugin anterior sin tocar nada más.

## Añadir un puerto nuevo

1. Escribir un ADR en `docs/arquitectura/decisiones/`.
2. Crear `ports/<nombre>.py` con un `Protocol` decorado con `@runtime_checkable`.
3. Exportarlo en `ports/__init__.py`.
4. Crear su clase de contrato en `tests/contracts/`.
5. Actualizar esta tabla.
