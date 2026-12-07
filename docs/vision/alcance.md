# Alcance

HazardCommons crece en incrementos verificados. No promete cobertura mundial antes de demostrar
una ingesta confiable.

## Quién se beneficia

- Estudiantes universitarios que preparan investigaciones, tesis y trabajos de curso.
- Investigadores de frecuencia de amenazas, exposición territorial e impactos documentados.
- Desarrolladores que necesitan datos estructurados de amenazas.
- Docentes que preparan material basado en evidencia.
- Organizaciones de la sociedad civil.
- Instituciones públicas y organizaciones locales que buscan fuentes existentes.
- Contribuidores de datos abiertos: conectores, esquemas, traducciones y documentación.

Una primera versión exitosa no necesita millones de usuarios. Basta con que resuelva un problema
real y acotado para al menos una persona y que esa solución sea reutilizable.

## MVP (mínimo producto viable)

1. Registro de fuentes documentado → `config/sources.toml`.
2. Un conector funcional a una fuente pública estable (candidata: USGS) → `plugins/connector-usgs`.
3. Metadatos de cada recuperación → `ArtifactStore` (implementado).
4. Dataset normalizado de eventos físicos → `ProcessSource`.
5. Validación y pruebas automatizadas → `Validator` + `tests/`.
6. Parquet reproducible y manifiesto legible por máquina → `BuildRelease`.
7. Flujo de trabajo local por línea de comandos → `hazardcommons-cli`.
8. Documentación para reproducir una release e inspeccionar su procedencia.

**Fuera del MVP:** aplicación web, API pública, servidor MCP, base global de impactos y dashboard geoespacial.

## Piloto Ecuador (después del MVP)

Fuentes candidatas: IG-EPN, INEC, SNGR e INAMHI. Que exista una institución o un sitio web no
garantiza una API estable, descarga masiva, formato legible por máquina, permiso de redistribución
ni completitud histórica. Cada conector pasa el [onboarding](../fuentes/onboarding.md).

## Capacidades posteriores

Solo cuando la base de datos sea confiable: más dominios y países, registros de impacto,
datasets territoriales de referencia, consultas con DuckDB, herramientas MCP opcionales,
interfaz de investigación opcional y API alojada si el uso real justifica el coste.

En esta arquitectura, cada una de esas capacidades es un plugin o un adaptador de entrada nuevo.
Ninguna requiere modificar el core.
