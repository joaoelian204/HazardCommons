# Contribuir

Son bienvenidas: evaluaciones de fuentes, conectores, mejoras de esquema, tests de calidad de
datos, documentación y traducciones, ejemplos reproducibles, reportes de errores y casos de uso.

## Contribuir un conector

1. Leer [Onboarding](../fuentes/onboarding.md) y completar la entrada en `config/sources.toml`.
2. Crear `plugins/connector-<fuente>/` tomando `connector-usgs` como plantilla.
3. Aportar: página oficial, dataset exacto, mecanismo de acceso, evidencia de licencia y términos,
   definiciones y unidades, cobertura, fixture permitido, limitaciones conocidas y tests.
4. Verificar `uv run pytest` y `uv run lint-imports`.

## Contribuir un plugin tecnológico

Seguir [Plugins](../arquitectura/plugins.md). Si el puerto tiene clase de contrato en
`tests/contracts/`, el plugin debe pasarla.

## Principios de contribución

- Nunca inventar, fabricar ni modificar observaciones en silencio.
- Nunca quitar procedencia para que un dataset parezca más limpio.
- Nunca fusionar registros sin conservar los vínculos de origen y la evidencia del emparejamiento.
- Nunca afirmar relaciones causales solo por proximidad.
- Nunca añadir una fuente como "oficial" sin verificar quién la publica.
- Preferir cambios pequeños y revisables.
- Documentar los cambios de esquema incompatibles.
- Incluir tests para las transformaciones de datos.
- **No importar librerías de terceros en el core.** CI lo bloquea.

## Reportar problemas de datos

Incluir: la fuente, el id o la URL del registro original, la fecha de recuperación, la release
del dataset y una descripción clara. No publicar información personal sensible de informes de
desastres en issues públicos.
