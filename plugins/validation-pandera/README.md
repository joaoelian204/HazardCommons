# validation-pandera

**Provee:** `Validator` · **Dependencias:** `hazardcommons-core`, `pandera[polars]>=0.20` · **Estado:** implementado y probado

Adaptador para reglas de validación tabular (tipos, rangos, nulabilidad, enums) con Pandera.

## Configuración

```toml
[plugins.settings.validation-pandera]
strict = true
```

## Desacoplar o reemplazar

- Deshabilitar sin desinstalar: añade `"validation-pandera"` a `plugins.disabled` en `hazardcommons.toml`.
- Eliminar: quítalo de `dependencies` en el `pyproject.toml` raíz y ejecuta `uv sync`.
- Reemplazar: cualquier plugin que provea `Validator` y pase los tests de `tests/contracts/` sirve.
