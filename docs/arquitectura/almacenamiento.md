# Almacenamiento

Arquitectura **local-first y por lotes**. El pipeline corre en un ordenador normal y, opcionalmente,
se programa con GitHub Actions. En la versión inicial no hay backend siempre encendido.

## Capas

### Bronze: fuente

Objetivo: preservar lo recuperado y de dónde vino. Puerto: `ArtifactStore`.

Contiene JSON, CSV, GeoJSON, NetCDF u otros artefactos permitidos, metadatos de la fuente,
registros de recuperación, checksums, errores y metadatos de respuesta.

El plugin `storage-filesystem` lo organiza así:

```text
data/bronze/<source_id>/objects/<sha[:2]>/<sha256>          bytes originales (si los términos lo permiten)
data/bronze/<source_id>/retrievals/<utc>_<sha[:12]>.json    un JSON por recuperación, nunca se sobrescribe
```

El registro de fuentes decide qué se puede guardar y publicar (`raw_retention`, `redistribution`).

### Silver: normalizada

Objetivo: hacer los registros interoperables sin ocultar su origen. Puerto: `TableStore`.

Incluye parseo y tipado; timestamps en UTC conservando la zona original cuando es relevante;
unidades convertidas solo de forma explícita y documentada; taxonomía común versionada;
validación de coordenadas y rangos físicos; detección de duplicados **sin borrar registros**;
índices espaciales como metadato derivado; y nulos y campos propios de cada fuente preservados.

### Gold: publicada

Objetivo: distribuir representaciones versionadas, documentadas y listas para análisis.

| Formato | Uso |
|---|---|
| Parquet (+ Zstandard) | Datos analíticos columnares |
| GeoParquet | Datos geoespaciales, siguiendo su especificación |
| JSON | Manifiestos, catálogos, metadatos pequeños |
| CSV | Solo exportaciones pequeñas de conveniencia, nunca como formato canónico |

## Estrategia para un solo desarrollador

- Sistema de archivos local para desarrollo y procesamiento.
- Git para código, esquemas, tests, documentación y manifiestos pequeños.
- GitHub Releases para artefactos públicos versionados, dentro de los límites vigentes.
- GitHub Actions solo para trabajos pequeños y acotados.
- Almacenamiento de objetos opcional, **después** de medir volumen, ancho de banda, peticiones y coste.
  Gracias a los puertos, sería un plugin `storage-<proveedor>` más.

**No** se versionan datasets grandes o cambiantes en el historial normal de Git. Tampoco se asume
que el plan gratuito de un proveedor sea permanente o suficiente.
