# Procedencia

## Campos de procedencia (`Provenance`)

| Campo | Significado |
|---|---|
| `source_id` | Identificador estable de la fuente registrada |
| `source_record_id` | Identificador original asignado por el proveedor |
| `source_record_url` | Enlace directo al registro original, si existe |
| `source_dataset` | Nombre exacto del producto o dataset de origen |
| `source_published_at` | Fecha de publicación o actualización según la fuente. **Nunca se inventa.** |
| `retrieved_at` | Instante UTC en que HazardCommons recuperó el material |
| `source_version` | Versión del dataset de origen, si la publica |
| `source_file_sha256` | Checksum del artefacto original retenido |
| `pipeline_version` | Versión o commit del código que lo procesó |
| `schema_version` | Versión del contrato de datos normalizado |
| `transformation_id` | Identificador de la transformación aplicada |
| `license_id` | Licencia o términos asociados a la fuente |
| `record_status` | Estado actual de ingesta y validación |

Si la fuente no publica una fecha, `source_published_at` queda en `None` y la fecha de
recuperación se guarda aparte.

## Naturaleza de cada valor (`ValueStatus`)

| Estado | Significado |
|---|---|
| `observed` | Reportado directamente como observación por una fuente |
| `reported` | Declarado en un informe de la fuente (p. ej. informe de situación) |
| `estimated_by_source` | La propia fuente lo identifica como estimación |
| `derived` | Calculado por HazardCommons a partir de entradas documentadas |
| `unknown` | No disponible |
| `not_applicable` | El campo no aplica |

Ver [ADR 0005](../arquitectura/decisiones/0005-null-no-es-cero.md).
