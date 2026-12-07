# 0002 — Descubrimiento de plugins por entry points

- **Estado:** aceptado
- **Fecha:** 2026-12-06

## Contexto

El kernel necesita encontrar los plugins instalados sin una lista fija en el código.

## Decisión

Cada plugin declara un entry point en el grupo `hazardcommons.plugins`. El kernel lo lee con
`importlib.metadata.entry_points` (stdlib). El nombre del entry point debe coincidir con
`Plugin.name`. `hazardcommons.toml` decide cuáles se acoplan (`enabled`, `disabled`).

El contrato del plugin está versionado con `PLUGIN_API_VERSION`. Un plugin con otra versión se rechaza.

## Consecuencias

- ✅ Un plugin publicado en PyPI por un tercero funciona igual que uno del workspace.
- ✅ Desinstalar el paquete basta para que desaparezca.
- ⚠️ Los entry points solo se actualizan al reinstalar: tras crear un plugin hay que ejecutar `uv sync`.
