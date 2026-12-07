# connector-sngr

**Provee:** conector `sngr-situation-reports` · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado y probado

Índice de los **informes de situación (SITREP) e infografías oficiales** de la Secretaría Nacional de Gestión de Riesgos
de Ecuador, leído de su API REST pública (`/wp-json/wp/v2/posts`). Se actualiza varias veces al día y cubre informes
nacionales, provinciales y cantonales (por ejemplo, San Vicente y Manabí durante El Niño 2026).

| Campo | Cómo se obtiene |
|---|---|
| `title` | Texto del enlace tal como lo publica la SNGR |
| `report_number`, `territory`, `period_start/end` | Extraídos del título; si no se reconocen quedan nulos |
| `document_url`, `document_format` | Enlace oficial al PDF/XLSX |
| `published_at`, `modified_at` | Fechas de la página que agrupa los informes |
| `quality_flags` | Inconsistencias de la propia fuente: PDF compartido, número o territorio que no coinciden con el archivo, periodo no legible |

- Las inconsistencias se **marcan**, nunca se corrigen.
- Este conector **no lee el contenido de los PDF**: las cifras de impacto (afectados, viviendas) son la siguiente etapa.
- Términos `search_terms` configurables (por defecto `SITREP`).
