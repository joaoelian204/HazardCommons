# Calidad y pruebas

Los tests verifican que el código funciona **y** que no tergiversa los datos.

## Organización de `tests/`

| Carpeta | Qué prueba | Ejemplos actuales |
|---|---|---|
| `unit/` | Reglas del dominio y del kernel | null ≠ 0, acoplar y desacoplar, bloqueos de onboarding |
| `contracts/` | Clases reutilizables que todo adaptador de un puerto debe pasar | `ArtifactStoreContract` |
| `plugins/` | Cada plugin contra su contrato y sus casos propios | `storage-filesystem` |
| `integration/` | Caso de uso real + plugins + dobles, sin red | ingesta completa, descubrimiento de plugins |
| `architecture/` | Fronteras: core solo con stdlib, plugins independientes | análisis AST de imports |
| `fixtures/` | Muestras pequeñas, permitidas y atribuidas | — |

Más los 3 contratos de `uv run lint-imports`.

## Categorías requeridas

**Unitarias:** parseo de timestamps, conversión de unidades, normalización de ids, faltantes, hashes, taxonomía.

**Contrato de conector:** campos y tipos esperados, paginación, respuesta vacía, error, cambio de
esquema, límites de tasa.

**Integridad:** los artefactos crudos no se modifican, los checksums coinciden, los ids de origen
siguen siendo rastreables, null no se convierte en cero, la salida normalizada se puede rastrear hasta la entrada.

**Integración:** un fixture atraviesa el pipeline completo, el Parquet se consulta con DuckDB, el
manifiesto describe la salida real y una ejecución fallida no reemplaza la última release válida.

**Reproducibilidad:** con los mismos fixtures, esquema y pipeline, la salida es equivalente. Los
metadatos no deterministas (horas de recuperación) se identifican aparte.

## Fixtures, no APIs en vivo

Los tests normales no dependen de que un proveedor esté en línea. Los tests en vivo son opt-in:

```bash
uv run pytest -m live
```

## Calidad de datos no es validez científica

Un registro puede pasar la validación de esquema y aun así estar incompleto, sesgado, ser
incierto o no servir para una pregunta concreta.
