# 0006 — Extraer cifras documentales conservando procedencia y evidencia

- **Estado:** aceptado
- **Fecha:** 2026-12-07

## Contexto

Los informes oficiales publican cifras de impacto en PDF, pero sus etiquetas, unidades, periodos y alcances territoriales
pueden variar. Convertirlas directamente al modelo canónico de eventos puede confundir conceptos que no son equivalentes
(por ejemplo, personas damnificadas y personas desplazadas), perder el texto que justifica una cifra o presentar una
estimación como un dato confirmado.

La lectura del PDF y la interpretación de sus etiquetas también dependen de tecnologías y fuentes distintas, por lo que
no deben acoplarse al core.

## Decisión

El core define puertos separados para extraer texto página por página y para interpretar cifras con reglas propias de
cada fuente. Una cifra reportada conserva su identificador de documento, etiqueta original, unidad, página, fragmento
de evidencia, ámbito y estado del valor. Las revisiones humanas se registran como decisiones independientes.

Los adaptadores rechazan documentos que no pueden interpretar con fiabilidad; no adivinan valores ni convierten
automáticamente estas cifras en observaciones canónicas. Los PDF escaneados requieren un plugin de OCR explícito.

## Consecuencias

- ✅ Se puede sustituir la tecnología de lectura de PDF sin cambiar el core.
- ✅ Los valores conservan procedencia y evidencia verificable, y quedan disponibles para revisión humana.
- ✅ La semántica y las expresiones reconocidas permanecen específicas de cada fuente.
- ⚠️ Los PDF sin capa de texto no se procesan hasta instalar un adaptador de OCR.
- ⚠️ Las cifras reportadas requieren consulta y revisión separadas de las observaciones canónicas.

## Alternativas consideradas

- Convertir las cifras de los informes directamente a `ImpactRecord`: rechazado porque podría igualar conceptos y alcances
  que la fuente no declara como equivalentes.
- Añadir lectura de PDF y reglas SNGR al core: rechazado porque acoplaría el core a tecnología y vocabulario de una fuente.
