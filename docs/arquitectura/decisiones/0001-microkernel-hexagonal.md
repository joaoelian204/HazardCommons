# 0001 — Core agnóstico: microkernel + arquitectura hexagonal

- **Estado:** aceptado
- **Fecha:** 2026-12-06

## Contexto

Queremos poder añadir, quitar o sustituir tecnologías (HTTP, formatos, motores de consulta,
validación, interfaces) rápidamente y sin reescribir la lógica del proyecto. Al mismo tiempo,
el proyecto lo mantiene una sola persona y el README prohíbe la complejidad prematura.

## Decisión

- `hazardcommons-core` contiene dominio, puertos (`typing.Protocol`), un kernel mínimo y casos de uso.
  Tiene **cero dependencias de terceros**.
- Cada tecnología es un paquete independiente en `plugins/` que implementa uno o más puertos.
- La CLI (y en el futuro, la API o MCP) es un adaptador de entrada en `packages/`.
- Las fronteras se hacen cumplir con import-linter (3 contratos) y con tests AST en `tests/architecture/`.

## Consecuencias

- ✅ Cambiar una tecnología = un plugin nuevo + una línea de configuración.
- ✅ El core se prueba sin red ni librerías pesadas, con dobles de prueba.
- ✅ Los conectores de fuentes tampoco dependen de una librería HTTP.
- ⚠️ Más archivos `pyproject.toml` que en un paquete único.
- ⚠️ Riesgo de sobre-ingeniería. Mitigación: el kernel tiene unas 300 líneas, sin framework de
  inyección de dependencias, y los plugins quedan como esqueletos hasta que hagan falta.

## Alternativas consideradas

- **Paquete único con módulos** (README original): más simple, pero las dependencias se filtran al core.
- **Framework de inyección de dependencias** (`dependency-injector`, `punq`): una dependencia más en el core y más magia.
- **pluggy**: potente, pero pensado para hooks, no para puertos tipados. Sería otra dependencia del core.
