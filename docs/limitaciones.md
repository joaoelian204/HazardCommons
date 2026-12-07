# Limitaciones conocidas

- La cobertura depende de las fuentes accesibles y legalmente reutilizables.
- La completitud histórica varía por país, institución, amenaza y periodo.
- Cada institución puede usar definiciones de evento y métodos de conteo de impactos distintos.
- Los informes pueden revisarse, retrasarse, estar incompletos o publicarse solo como documentos.
- Los límites geográficos y los códigos administrativos cambian con el tiempo.
- Algunos registros no se pueden emparejar con confianza entre fuentes.
- Los informes de impacto pueden describir periodos o ámbitos geográficos distintos.
- Los servicios gratuitos de hosting y automatización tienen cuotas y términos que cambian.
- No hay disponibilidad garantizada ni servicio de nivel de emergencia.

Estas limitaciones no son motivo para ocultar la incertidumbre: forman parte de la documentación
de los datasets y deben ser visibles para los usuarios.

## Limitaciones de la implementación actual

- Solo `storage-filesystem` está implementado. Los demás plugins son esqueletos (fase 1).
- `SourceArtifact` carga el contenido completo en memoria. Falta una variante en streaming para
  archivos grandes.
- Falta el texto completo de la licencia en `LICENSE`.
