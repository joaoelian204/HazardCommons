# query-duckdb

**Provee:** `QueryEngine` · **Dependencias:** `hazardcommons-core`, `duckdb>=1.0` · **Estado:** implementado y probado

Adaptador para SQL local sobre Parquet publicado con DuckDB.

## Configuración

```toml
[plugins.settings.query-duckdb]
database = ":memory:"
read_only = true
```

## Desacoplar o reemplazar

- Deshabilitar sin desinstalar: añade `"query-duckdb"` a `plugins.disabled` en `hazardcommons.toml`.
- Eliminar: quítalo de `dependencies` en el `pyproject.toml` raíz y ejecuta `uv sync`.
- Reemplazar: cualquier plugin que provea `QueryEngine` y pase los tests de `tests/contracts/` sirve.
