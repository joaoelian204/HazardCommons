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
