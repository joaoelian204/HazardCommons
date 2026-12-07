# tables-polars

**Provee:** `TableStore` · **Dependencias:** `hazardcommons-core`, `polars>=1.0`, `pyarrow>=15` · **Estado:** implementado y probado

Adaptador para tablas silver/gold en Parquet + Zstandard con Polars/PyArrow.

## Configuración

```toml
[plugins.settings.tables-polars]
root = "data"
compression = "zstd"
```

## Desacoplar o reemplazar

- Deshabilitar sin desinstalar: añade `"tables-polars"` a `plugins.disabled` en `hazardcommons.toml`.
- Eliminar: quítalo de `dependencies` en el `pyproject.toml` raíz y ejecuta `uv sync`.
- Reemplazar: cualquier plugin que provea `TableStore` y pase los tests de `tests/contracts/` sirve.
