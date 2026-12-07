# 0003 — Configuración en TOML leída con la stdlib

- **Estado:** aceptado
- **Fecha:** 2026-12-06

## Contexto

El README original proponía `sources.yaml` y `pipeline.yaml`. Leer YAML requiere PyYAML o
ruamel, lo que rompería la regla de "core sin dependencias".

## Decisión

Se usa TOML (`hazardcommons.toml`, `config/sources.toml`, `config/pipeline.toml`), leído con
`tomllib`, que forma parte de la biblioteca estándar desde Python 3.11.

## Consecuencias

- ✅ El core sigue con cero dependencias.
- ✅ TOML ya es el formato de `pyproject.toml`, así que los contribuidores lo conocen.
- ⚠️ Desviación respecto al README original, documentada en [Viabilidad](../../viabilidad.md).
- Si en el futuro se necesitara YAML, se añadiría como plugin que provea `SourceCatalog`.
