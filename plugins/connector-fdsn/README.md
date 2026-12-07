# connector-fdsn

**Provee:** un conector por cada `source_id` configurado · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado y probado

Conector genérico para cualquier servicio [FDSN event](https://www.fdsn.org/webservices/) en formato `text`.
Añadir otra agencia sísmica que implemente el estándar no requiere código: basta con registrarla en
`config/sources.toml` (`access_url`, `format = "fdsn-text"`) y añadir su `source_id` aquí:

```toml
[plugins.settings.connector-fdsn]
sources = ["emsc-earthquakes"]
window_days = 7
max_results = 20000
```

- Parte la ventana de tiempo a la mitad si alcanza `max_results`.
- HTTP 204 (sin resultados) se trata como ventana vacía.
- El formato texto no publica el tipo de evento: se asume sismo y queda `event_type_assumed = true`.
- Se preservan `Author`, `Contributor`, `Catalog`, `MagAuthor` y `EventLocationName`. En Ecuador,
  `Author = QUI` identifica soluciones del IG-EPN redistribuidas por EMSC.
