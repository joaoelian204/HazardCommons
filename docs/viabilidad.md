# Análisis de viabilidad

**Veredicto: viable**, siempre que se respete el alcance por fases que define el propio proyecto.

Fecha del análisis: 2026-12-06. Se revisa al cerrar cada fase del [roadmap](vision/roadmap.md).

## Por qué es viable

| Factor | Evaluación |
|---|---|
| Alcance técnico del MVP | Pequeño: 1 conector, 1 esquema, Parquet y manifiesto. Lo puede hacer una persona. |
| Coste de infraestructura | Prácticamente nulo: local-first, sin servidores siempre encendidos. |
| Madurez del stack | Python, uv, Polars, PyArrow, DuckDB y Pandera son herramientas estables y bien documentadas. |
| Fuente piloto | USGS es una fuente técnicamente accesible y documentada. Sus términos y límites aún hay que confirmarlos. |
| Diferenciación | Lo valioso es la procedencia y la reproducibilidad, no "tener más datos". Eso escasea. |
| Arquitectura | Ya verificada: el core no depende de ninguna tecnología, 3 contratos de import-linter se cumplen y los tests pasan. |

## Riesgos y mitigaciones

| # | Riesgo | Impacto | Probabilidad | Mitigación |
|---|---|---|---|---|
| R1 | **Términos de uso** restrictivos o poco claros (p. ej. EM-DAT) | Alto | Alta | `Permission.UNKNOWN` se trata como prohibido. El modo "solo metadatos" está implementado en `ArtifactStore`. |
| R2 | Fuentes de Ecuador solo en **PDF o portal** sin API (SNGR, INAMHI) | Alto | Alta | Hacer el piloto de Ecuador solo después del primer conector estable. Aceptar `access_method = "report"` con ingesta manual documentada. |
| R3 | **Emparejar eventos entre fuentes** es científicamente delicado | Alto | Media | Va en la fase 2. Solo se proponen candidatos y nunca se fusionan en silencio. Los umbrales se configuran y se muestran. |
| R4 | **Sobre-ingeniería**: la arquitectura de plugins choca con "simplicidad para un solo desarrollador" | Medio | Media | El kernel tiene unas 300 líneas, sin framework de inyección de dependencias. Los plugins tecnológicos son esqueletos hasta que hagan falta. |
| R5 | **Límites de GitHub** (tamaño de releases, minutos de Actions) | Medio | Media | Medir el tamaño real antes de publicar. El puerto `Publisher` permite cambiar a almacenamiento de objetos sin tocar el core. |
| R6 | **Cambios de esquema** en las fuentes | Medio | Alta | Tests de contrato con fixtures. Bronze inmutable para poder reprocesar. |
| R7 | **Sostenibilidad** con un solo mantenedor | Alto | Media | Alcance pequeño, documentación modular y criterios de salida por fase. |
| R8 | **Mal uso** (decisiones de emergencia, afirmaciones causales) | Alto | Baja | Advertencias en la documentación. `causal_claim_status = not_established` por defecto. |

## Qué haría inviable el proyecto

- Intentar cobertura global antes de tener un conector confiable.
- Construir el dashboard o la API antes que los datos.
- Publicar datos de fuentes con términos desconocidos.

## Desviaciones respecto al README original

| README original | Esta estructura | Motivo |
|---|---|---|
| `config/sources.yaml` | `config/sources.toml` | El core lee TOML con `tomllib` (stdlib) sin dependencias. Ver [ADR 0003](arquitectura/decisiones/0003-configuracion-toml.md). |
| Paquete único `src/hazardcommons/` | Workspace: `packages/core`, `packages/cli`, `plugins/*` | Pediste un core acoplable: cada tecnología es un paquete que se añade o quita. Ver [ADR 0001](arquitectura/decisiones/0001-microkernel-hexagonal.md). |
| Pydantic para contratos | `dataclasses` en el core, Pandera en un plugin | Pydantic sería una dependencia del core. La validación tabular queda en un plugin. |
