# 0005 — Null no es cero: estado explícito de cada valor

- **Estado:** aceptado
- **Fecha:** 2026-12-06

## Contexto

Confundir "no reportado" con "cero" es el error más dañino posible en datos de impacto. Tampoco
basta con un `None`: hay que distinguir observado, reportado, estimado por la fuente, derivado,
desconocido y no aplicable.

## Decisión

Toda medida de impacto o métrica física es un `Measured[T]` con `value`, `status` (`ValueStatus`)
y `unit`. El tipo hace imposible, por construcción:

- un valor `None` con estado `observed`, `reported`, `estimated_by_source` o `derived`;
- un valor presente (incluido `0`) con estado `unknown` o `not_applicable`.

Los campos de `ImpactRecord` empiezan en `Measured.unknown()`, nunca en `0`.

## Consecuencias

- ✅ El invariante está en el tipo y lo prueban `tests/unit/test_measured.py`.
- ⚠️ Al serializar a Parquet, cada medida ocupa varias columnas (`<campo>`, `<campo>_status`,
  `<campo>_unit`). El plugin `tables-polars` lo definirá en la fase 1.
