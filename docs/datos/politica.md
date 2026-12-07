# Política de integridad de datos

Esta es la parte más importante de HazardCommons.

## Cuatro capas de información, nunca confundidas

| Capa | Qué es | Tipo en el core |
|---|---|---|
| 1. Artefacto de fuente | El archivo o respuesta exactos, si se permite retenerlos | `SourceArtifact` |
| 2. Registro de fuente | El registro como lo representa el proveedor, con su id y valores originales | `SourceRecord` |
| 3. Registro normalizado | Representación mapeada al esquema común | `PhysicalEvent`, `ImpactRecord` |
| 4. Resultado derivado | Cálculo, agregación, asignación espacial o salida analítica | `Measured(status=DERIVED)` + `Transformation` |

Un valor normalizado no es necesariamente la representación original. Un derivado no es un valor observado.

## Datos crudos inmutables

- Nunca se edita en el lugar un artefacto descargado.
- Nunca se reemplaza en silencio una instantánea anterior.
- Se guardan la hora de recuperación y el SHA-256.
- Se conservan la URL de origen y los metadatos.
- El almacenamiento está direccionado por contenido o versionado.
- Si la fuente corrige o elimina un registro, se conserva el historial de lo recuperado (cuando
  está permitido) y se registra el nuevo estado.
- Si los términos prohíben retener el archivo, solo se guarda lo que permiten.

`storage-filesystem` ya hace cumplir estas reglas (ver `tests/contracts/artifact_store.py`).

## Correcciones de la fuente

Cuando un proveedor revisa una magnitud, corrige coordenadas o elimina un registro, se registra:
la versión o checksum anterior, la nueva, las horas de recuperación, los campos que cambiaron
(si se pueden comparar), los metadatos de publicación de la fuente y la release del pipeline que
observó el cambio.

Una corrección del proveedor **no se describe como corrección de HazardCommons**.

## Datos derivados

Todo campo o dataset derivado documenta: la fórmula o transformación, las columnas y registros
de entrada, las unidades, los supuestos espaciales y temporales, el tratamiento de faltantes,
las versiones de software y esquema, y las limitaciones conocidas.

Un valor derivado nunca se presenta como si lo hubiera reportado una institución.
