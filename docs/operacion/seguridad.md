# Seguridad, privacidad y límites operativos

- Solo endpoints públicos y autorizados, y datasets permitidos.
- Sin claves de API ni credenciales en Git. Secrets de GitHub Actions solo si la fuente los exige
  legítimamente y sus términos permiten el acceso automatizado.
- **Sin datos personales** de informes de desastres salvo necesidad justificada, legal y
  documentada. Por defecto se evitan los datos a nivel de persona.
- Nunca publicar nombres, teléfonos, direcciones u otros datos identificativos de personas afectadas.
- Tratar archivos descargados y respuestas de API como **entrada no confiable**: limitar tamaño,
  redirecciones y tiempo de procesamiento (`http-httpx`, ajuste `max_response_bytes`).
- Nunca ejecutar contenido descargado.
- Fijar y revisar dependencias (`uv.lock`).
- Permisos mínimos en los workflows.
- No exponer rutas locales, secretos ni logs internos en releases públicas.
- Copias de seguridad de los metadatos del proyecto y de los manifiestos de release.

## Coste local

Local-first no significa gratis: consume disco, ancho de banda, tiempo de cómputo,
mantenimiento y tiempo de las personas. Se mide y se documenta.
