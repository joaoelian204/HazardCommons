# 0004 — Local-first y por lotes, sin backend siempre encendido

- **Estado:** aceptado
- **Fecha:** 2026-12-06

## Contexto

Un solo mantenedor, sin presupuesto para servidores, con la necesidad de demostrar primero que
los datos son confiables.

## Decisión

El pipeline se ejecuta localmente por lotes (una fuente o un rango a la vez). La programación
periódica es opcional (GitHub Actions). No hay API, base de datos ni frontend en el MVP.

## Consecuencias

- ✅ Coste casi nulo y reproducible con `git clone` + `uv sync`.
- ✅ Un usuario puede clonar, ejecutar un conector, inspeccionar la procedencia y consultar Parquet en local.
- ⚠️ Sin disponibilidad garantizada ni servicio en tiempo real (es intencional, ver [Limitaciones](../../limitaciones.md)).
