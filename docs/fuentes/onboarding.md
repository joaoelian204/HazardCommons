# Onboarding de una fuente

Un conector no se marca `active` solo porque exista una URL.

## Checklist

Documentar en `config/sources.toml` (los campos marcados con ⚙ los comprueba `Source.activation_blockers()`):

- [ ] Institución y editor responsable (`institution_name`).
- [ ] Nombre exacto del dataset o producto (`dataset_name`).
- [ ] Página oficial (`official_landing_url`) y ⚙ endpoint o URL de descarga (`access_url`).
- [ ] Mecanismo de acceso: API, archivo masivo, portal, informe o manual (`access_method`).
- [ ] ⚙ Formato (`format`) y esquema.
- [ ] Cobertura geográfica y temporal (`coverage_start`, `coverage_end`).
- [ ] Frecuencia de actualización **según el proveedor**, no supuesta (`documented_update_frequency`).
- [ ] Unidades, definiciones, clasificaciones y limitaciones conocidas (`known_limitations`).
- [ ] Fecha de publicación y versión, si existen.
- [ ] ⚙ Licencia o términos de uso (`license_id` / `terms_url`), incluidas restricciones de redistribución.
- [ ] ⚙ Atribución y formato de cita exigidos (`attribution_text`).
- [ ] Límites de tasa, autenticación y restricciones operativas.
- [ ] ⚙ Si se pueden guardar los archivos crudos (`raw_retention`).
- [ ] ⚙ Si se pueden redistribuir (`redistribution`).
- [ ] Última recuperación exitosa y última validación de esquema.

Además, para el conector:

- [ ] Fixture pequeño, permitido y atribuido en `tests/fixtures/<source_id>/`.
- [ ] Tests de `fetch`, `parse` y `normalize` con respuestas vacías, errores y cambios de esquema.
- [ ] Test en vivo opcional, marcado con `@pytest.mark.live`.

## Términos poco claros

Si los términos no están claros, `raw_retention` y `redistribution` quedan en `unknown`, que el
sistema trata como **prohibido**. Se pueden publicar solo metadatos y enlaces, pero esa decisión
se documenta.

## Flujo

```text
candidate ──► under_review ──► active ◄──► degraded
                   │             │
                   ▼             ▼
                retired ◄──── paused
```
