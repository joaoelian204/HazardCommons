# Roadmap

Una fase se completa cuando cumple sus **criterios de salida**, no cuando se termina de escribir su código.

## Fase 0 — Fundación

- [x] Estructura del repositorio (workspace con core + plugins).
- [x] Core agnóstico con contratos de arquitectura verificados (`lint-imports`).
- [x] Formato del registro de fuentes (`config/sources.toml`) y vocabulario de estados.
- [x] Documentación de arquitectura y alcance.
- [ ] Añadir el texto completo de la licencia Apache-2.0 en `LICENSE`.
- [ ] Política de datos y de atribución revisada por el mantenedor.
- [ ] Reglas de versionado de esquema.
- [ ] Guía de contribución y plantillas de issues completas.

**Salida:** un contribuidor entiende qué hace el proyecto, qué no hace y cómo se tratan los datos de origen.

## Fase 1 — Primer conector confiable

- [ ] Evaluar USGS y documentar sus términos (`docs/fuentes/onboarding.md`).
- [x] Implementar `http-httpx` (timeouts, reintentos, límites).
- [x] Implementar `connector-usgs` (`fetch` / `parse` / `normalize`) con ventanas acotadas.
- [x] Capturar metadatos de recuperación y checksums (`storage-filesystem`).
- [x] Añadir fixtures permitidos.
- [x] Esquema v0.1.0 de `physical_events`.
- [x] Implementar `validation-pandera` y `tables-polars`.
- [x] `ProcessSource`, `BuildRelease`, manifiesto y diccionario de datos.
- [ ] Instrucciones de reproducibilidad.

**Salida:** otro desarrollador reproduce el dataset de muestra localmente y rastrea cada registro hasta la fuente.

## Fase 2 — Piloto Ecuador

- [ ] Evaluar una fuente ecuatoriana y sus condiciones de acceso.
- [ ] Datos administrativos de referencia con versión.
- [x] Preservar los identificadores geográficos originales.
- [ ] Documentar cambios de límites y códigos.
- [x] Segundo conector, solo cuando el primero sea estable.
- [x] Plugin `matching-spatiotemporal`: candidatos entre fuentes con evidencia y umbrales visibles.
- [x] Revisión humana de candidatos (`hazardcommons review`).
- [ ] Vínculos fuente→evento canónico (`event_source_links`) a partir de las revisiones confirmadas.
- [ ] Dataset piloto e informe de limitaciones.

**Salida:** descubrimiento útil entre fuentes sin ocultar definiciones incompatibles ni emparejamientos inciertos.

## Fase 3 — Acceso listo para investigación

- [x] Ejemplos de consultas con DuckDB (`query-duckdb`).
- [x] Notebooks o scripts reproducibles.
- [x] Citas exportables desde metadatos verificados.
- [x] Comparación entre releases e informes de cambios en las fuentes.

**Salida:** un estudiante o investigador responde una pregunta definida y reproduce la selección y los cálculos.

## Fase 4 — Interfaces opcionales

- [ ] Evaluar la demanda de una interfaz web.
- [ ] Catálogo y búsqueda ligeros.
- [ ] Mapas y gráficos solo donde mejoren la comprensión.
- [ ] Evaluar herramientas MCP (adaptador de entrada, igual que la CLI).
- [ ] Todo el núcleo debe seguir siendo usable sin interfaz.

**Salida:** la interfaz resuelve un problema demostrado y no sustituye la calidad de los datos.

## Fase 5 — Comunidad sostenible

- [ ] Sumar mantenedores y revisores de dominio.
- [ ] Más países y dominios de amenaza.
- [ ] Revisar costes de hosting con métricas reales.
- [ ] Políticas de release y soporte.
- [ ] Evaluar becas o colaboraciones institucionales sin comprometer la independencia.

**Salida:** el crecimiento se sostiene con procesos mantenibles, costes transparentes y participación de la comunidad.
