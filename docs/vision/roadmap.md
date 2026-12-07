# Roadmap

Una fase se completa cuando cumple sus **criterios de salida**, no cuando se termina de escribir su código.

## Estado actual

El repositorio ya contiene un pipeline ejecutable, conectores para varias fuentes, cobertura territorial de Ecuador,
consultas reproducibles y extracción trazable de cifras documentales. Eso describe el estado técnico del código; **no**
significa que todas las fuentes estén aprobadas para redistribución ni que sus resultados tengan validación científica.
Los términos de uso y la atribución siguen pendientes para algunas fuentes, que permanecen marcadas en el
[registro de fuentes](https://github.com/joaoelian204/HazardCommons/blob/main/config/sources.toml).

La prioridad es cerrar la evaluación de fuentes, documentar límites y producir un piloto reproducible antes de ampliar
la interfaz o la cobertura geográfica.

## Fase 0 — Fundación

- [x] Estructura del repositorio (workspace con core + plugins).
- [x] Core agnóstico con contratos de arquitectura verificados (`lint-imports`).
- [x] Formato del registro de fuentes (`config/sources.toml`) y vocabulario de estados.
- [x] Documentación de arquitectura y alcance.
- [x] Añadir el texto completo de la licencia Apache-2.0 en `LICENSE`.
- [ ] Política de datos y de atribución revisada por el mantenedor.
- [ ] Reglas de versionado de esquema.
- [x] Guía de contribución y plantillas de issues disponibles.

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
- [x] Instrucciones de reproducibilidad y ejecución local documentadas.

**Salida:** otro desarrollador reproduce el dataset de muestra localmente y rastrea cada registro hasta la fuente.

## Fase 2 — Piloto Ecuador

- [x] Evaluar fuentes ecuatorianas y documentar su estado de acceso y limitaciones.
- [x] Incorporar datos administrativos de referencia con versión identificada.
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
