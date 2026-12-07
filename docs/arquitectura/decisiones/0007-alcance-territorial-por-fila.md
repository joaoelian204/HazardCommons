# 0007 — Alcance territorial por fila en cifras documentales

- **Estado:** aceptado
- **Fecha:** 2026-12-07

## Contexto

Un informe puede tener un territorio general (por ejemplo, una provincia) y contener una tabla con cifras para varios
cantones. Asignar a cada fila el territorio del informe pierde ese detalle y puede hacer que una cifra local parezca un
total provincial. Guardar el cantón solo dentro de la evidencia tampoco permite filtrar o revisar las cifras por
territorio.

## Decisión

`ParsedFigure` puede especificar opcionalmente su propio `territory` y `territorial_scope`. El caso de uso usa esos
valores para la fila cuando están presentes; las cifras del resumen sin esos valores conservan el territorio y el
alcance del informe. Los adaptadores de cada fuente deciden de forma conservadora cuándo una fila tiene un territorio
identificable.

El identificador de una cifra con alcance territorial por fila incluye el territorio, para que no colisione con otra
cifra del mismo indicador y documento. Las cifras de resumen mantienen su identificador existente.

## Consecuencias

- ✅ Las cifras de tablas se pueden consultar por su territorio sin cambiar el esquema de `reported-figures`.
- ✅ La procedencia del informe, la provincia, el periodo y la evidencia se conserva.
- ✅ Los adaptadores solo asignan territorio cuando la estructura de la fuente lo identifica explícitamente.
- ⚠️ Los informes con tablas por evento u otros formatos requieren reglas específicas antes de extraerlos.

## Alternativas consideradas

- Usar el territorio general del informe para todas las cifras: rechazado porque atribuiría filas cantonales a la
  provincia completa.
- Incluir el cantón solo en `indicator_label` o `evidence`: rechazado porque no permitiría consultar el territorio de
  forma estructurada.
