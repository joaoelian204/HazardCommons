# Etapas del pipeline

Cada conector implementa una interfaz pequeña y común, y se prueba de forma independiente.

| # | Etapa | Caso de uso | Puertos | Estado |
|---|---|---|---|---|
| 1 | Recuperación | `IngestSource` | `SourceConnector.fetch`, `HttpClient`, `Clock` | Caso de uso listo; falta el conector |
| 2 | Bronze | `IngestSource` | `ArtifactStore` | ✅ |
| 3 | Normalización | `ProcessSource` | `SourceConnector.parse/normalize` | Fase 1 |
| 4 | Validación | `ProcessSource` | `Validator` | Fase 1 |
| 5 | Publicación | `BuildRelease` | `TableStore`, `Publisher` | Fase 1 |

## 1. Recuperación

- Solo endpoints oficiales documentados o descargas permitidas.
- Timeouts de conexión y lectura, y reintentos acotados con backoff exponencial y jitter (`http-httpx`).
- Respetar límites de tasa y términos. User-Agent identificable.
- Paginación y límites de resultados del proveedor (en el conector).
- Hora de recuperación en UTC (`Clock`). Estado HTTP, URL y checksum.
- No volver a descargar archivos históricos grandes si se puede hacer de forma incremental.
- **No** eludir autenticación, controles de acceso ni restricciones de uso.

## 2. Bronze

Se guarda el artefacto solo si está permitido. Los bytes originales nunca cambian. Ver
[Almacenamiento](../arquitectura/almacenamiento.md).

## 3. Normalización

Mapeo a esquemas comunes versionados. Se preservan el id original y los atributos propios de la
fuente. Se registra toda conversión de unidades. No se infieren campos faltantes. Los valores
originales y normalizados se pueden distinguir. Se registra la versión de la transformación.

## 4. Validación

Campos y tipos requeridos; parseo y orden de timestamps; rangos de coordenadas; rangos físicos
del dominio con excepciones por fuente; unidades y enums permitidos; candidatos a duplicado;
reglas de nulabilidad; integridad referencial; cambios de esquema en la fuente.

**Una validación fallida nunca sobrescribe el último dataset válido publicado.**

## 5. Publicación

Escribir en ubicación temporal → validar la salida completa → calcular checksums → generar el
manifiesto y el diccionario → publicar una versión inmutable → actualizar el puntero `latest`
solo al final → mantener disponible la release anterior.
