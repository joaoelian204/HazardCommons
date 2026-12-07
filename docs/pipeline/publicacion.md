# Publicación y distribución

## Contenido de cada release

Parquet versionado (donde se permite redistribuir), `manifest.json`, catálogo de fuentes,
diccionario de datos, notas de cambios, checksums, versiones de pipeline y esquema, e
instrucciones de reproducción.

GitHub Releases puede servir para artefactos pequeños o medianos, dentro de sus límites vigentes.
No es un hosting de datos ilimitado.

## Manifiesto (estructura ilustrativa)

Corresponde a `ReleaseManifest` / `DatasetEntry` en el core. Los manifiestos reales **se generan**
a partir de los archivos publicados.

```json
{
  "project": "HazardCommons",
  "release": "v0.1.0",
  "created_at": "2026-01-01T00:00:00Z",
  "pipeline_version": "git-commit-sha",
  "schema_version": "0.1.0",
  "datasets": [
    {
      "dataset_id": "physical-events",
      "path": "physical-events/year=2025/part-000.parquet",
      "format": "parquet",
      "compression": "zstd",
      "row_count": null,
      "sha256": "generated-at-build-time",
      "source_ids": ["usgs-earthquakes"],
      "license_notes": "See source-specific terms and attribution."
    }
  ]
}
```

Nunca se publican hashes de relleno, conteos inventados ni fechas ilustrativas como metadatos reales.

## Versionado

Identificadores de release inmutables. Cada ingesta o transformación nueva produce una versión
nueva. Se versionan por separado: proyecto, esquema, pipeline, cada dataset de origen y cada
taxonomía o dataset de referencia.

## Almacenamiento de objetos opcional

Antes de adoptarlo (por ejemplo, Cloudflare R2) se mide: volumen almacenado, peticiones, egress,
coste de operaciones, necesidades de backup, términos y precios vigentes, y si alcanza el plan
gratuito. Entraría como plugin que provea `Publisher` o `ArtifactStore`.

No se promete "coste cero para siempre".
