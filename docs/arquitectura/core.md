# El core (`hazardcommons-core`)

Paquete en `packages/core/`. **Cero dependencias de terceros.** Se instala y se prueba solo.

## Capas internas

import-linter verifica las capas: una capa solo puede importar las que están por debajo.

```text
application   ← casos de uso
kernel        ← composición y ciclo de vida de plugins
config        ← lectura de TOML
ports         ← contratos (typing.Protocol)
domain        ← entidades e invariantes, sin E/S
```

### `domain/`

Python puro, `dataclasses` inmutables (`frozen=True, slots=True`) y `StrEnum`.

| Módulo | Contenido |
|---|---|
| `values.py` | `Measured[T]` y `ValueStatus`: el invariante "null ≠ 0" está en el tipo |
| `sources.py` | `Source`, `SourceStatus`, `Permission`, `activation_blockers()` |
| `provenance.py` | `Provenance`: campos de procedencia de cada registro |
| `records.py` | `SourceArtifact` (bytes + SHA-256), `ArtifactRef`, `SourceRecord` |
| `events.py` | `PhysicalEvent`, `IdentityStatus` |
| `impacts.py` | `ImpactRecord`: todas las medidas empiezan en `unknown` |
| `relationships.py` | `EventSourceLink`, `EventRelationship` (`causal_claim_status = not_established`) |
| `releases.py` | `Transformation`, `ReleaseManifest`, `DatasetEntry` |

### `ports/`

Ver [Puertos](puertos.md).

### `kernel/`

| Pieza | Responsabilidad |
|---|---|
| `Registry` | Mapa puerto→fábrica con el **proveedor** de cada enlace. Crea las instancias de forma perezosa. `remove_provider()` desacopla un plugin entero. |
| `PluginContext` | Lo único que ve un plugin: `name`, `settings`, `bind()`, `add_connector()`, `resolve()`. |
| `Plugin` | Contrato: `name`, `api_version`, `register(ctx)`. |
| `Kernel` | `boot(config)` descubre los entry points y acopla los habilitados. `install()` / `uninstall()` son atómicos. |

Garantías del kernel (cubiertas por `tests/unit/test_kernel.py`):

- Dos plugins no pueden proveer el mismo puerto sin decirlo explícitamente (`replace=True`).
- Si `register()` falla a medias, no quedan enlaces huérfanos.
- Un plugin con otra versión de API se rechaza con un mensaje claro.
- `uninstall()` deja el sistema como si el plugin nunca hubiera existido.

El core solo enlaza por sí mismo lo que es estándar: `Clock` (reloj del sistema) y `SourceCatalog`
(desde `sources.toml`). Ambos se pueden reemplazar.

### `config/`

`KernelConfig.from_toml()` y `load_sources()`. Solo usan `tomllib` ([ADR 0003](decisiones/0003-configuracion-toml.md)).

### `application/`

| Caso de uso | Estado | Puertos que usa |
|---|---|---|
| `IngestSource` | Implementado | `SourceConnector`, `HttpClient`, `Clock`, `ArtifactStore` |
| `ProcessSource` | Fase 1 | `ArtifactStore`, `SourceConnector`, `Validator`, `TableStore` |
| `BuildRelease` | Fase 1 | `TableStore`, `Validator`, `Publisher` |

`IngestSource` aplica las reglas de negocio sin conocer tecnologías: solo ingiere fuentes
`active` o `degraded`, y decide si retiene los bytes según los términos de la fuente.

## Qué NO va en el core

- Cualquier `import` de un paquete de terceros.
- Lógica específica de una fuente (va en su conector).
- Formatos de archivo concretos (Parquet, GeoParquet, NetCDF): van en plugins.
- Interfaces de usuario.
