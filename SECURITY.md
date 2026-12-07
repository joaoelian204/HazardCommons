# Política de seguridad

## Versiones con soporte

El proyecto está en desarrollo temprano (`0.x`). Solo se corrigen problemas en la rama `main`.

## Reportar una vulnerabilidad

**No abras un issue público.** Usa el reporte privado de GitHub:
[Security → Report a vulnerability](https://github.com/joaoelian204/HazardCommons/security/advisories/new).

Incluye la descripción, los pasos para reproducirla y el impacto que estimas. Recibirás respuesta en cuanto sea
posible; al ser un proyecto mantenido por una sola persona, no se garantizan plazos.

## Alcance relevante

- Ejecución o lectura de contenido descargado de fuentes externas (entrada no confiable).
- Rutas de archivo, enlaces simbólicos y escritura fuera de `data/`.
- Inyección SQL en las vistas o consultas de DuckDB.
- Exposición de credenciales o de datos personales en releases.

HazardCommons **no** es un sistema de alerta temprana: un fallo en los datos no es un incidente de seguridad
pública, pero sí un problema de datos que debe reportarse con la plantilla correspondiente.
