# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). El proyecto sigue
[Versionado Semántico](https://semver.org/lang/es/) para el código; los datasets se versionan aparte
(ver `docs/pipeline/publicacion.md`).

## [Sin publicar]

### Añadido
- Core agnóstico (solo stdlib) con dominio, puertos, kernel de plugins y casos de uso.
- Fase 1: conector USGS, cliente HTTP con reintentos, Parquet con Polars, validación con Pandera,
  publicación inmutable con manifiesto y diccionario, consultas con DuckDB, CLI y Docker.
- Fase 2: conector FDSN genérico (EMSC, que incluye soluciones del IG-EPN), emparejamiento espaciotemporal
  entre fuentes, registro de transformaciones y piloto de Ecuador.
- Documentación modular con MkDocs y registro de decisiones (ADR).
- Fase 3: historial de correcciones de la fuente (`changes`), comparación de releases (`diff`), citas en texto y
  BibTeX solo con metadatos verificados (`cite`), revisión humana de candidatos (`review`), `query --file` y
  consultas SQL versionadas en `research/`.

- Multiamenaza: series temporales en el core, índice ONI de NOAA, lluvia y caudal de Open-Meteo para 12 lugares de
  Ecuador (incluidos San Vicente, Manta, Chone y Pedernales), eventos GDACS, fases ENSO derivadas (`enso`) y el piloto
  `ecuador-multihazard.sh`, con consultas 06–10.

- Cobertura nacional de Ecuador: índice de informes de situación de la SNGR (API REST oficial, 24 provincias, marcas de
  inconsistencia), cartografía cantonal oficial (222 cantones, punto representativo derivado), `locations export` y
  lluvia y caudal diarios por cantón. Consultas 11 y 12.

- Cifras oficiales de impacto: extracción de texto de PDF (`extraction-pypdf`), lector de cifras de la SNGR con
  vocabulario controlado, `figures extract` y `figures review`, datasets `reported-figures` y `figure-reviews`.
- DuckDB expone vistas vacías tipadas para datasets que aún no tienen archivos.

### Corregido
- `tables-polars` escribe con los tipos del contrato: las columnas vacías ya no impiden consultar particiones juntas.

### Cambiado
- DuckDB trabaja siempre en UTC, para que los resultados no dependan de la zona horaria de la máquina.
- La CLI se separó en módulos (`session`, `research`).
