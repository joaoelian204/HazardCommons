# connector-usgs

**Provee:** conector `usgs-earthquakes` · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado y probado

Conector del catálogo de sismos del [USGS Earthquake Hazards Program](https://earthquake.usgs.gov/).
Es el candidato para el primer conector del MVP.

No importa ninguna librería HTTP: recibe un `HttpClient` y un `Clock` por los puertos del core,
así que se prueba con fixtures y un cliente falso, sin red.

## Checklist antes de marcar la fuente `active`

Ver `docs/fuentes/onboarding.md`. En `config/sources.toml` la fuente está como `under_review`.

- [ ] Confirmar endpoint, formato y parámetros de consulta.
- [ ] Confirmar límite de resultados por consulta y la estrategia de paginación.
- [ ] Documentar términos, atribución y permiso de retención y redistribución.
- [ ] Añadir un fixture pequeño y permitido en `tests/fixtures/usgs/`.
- [ ] Tests de contrato: respuesta vacía, error, cambio de esquema.
