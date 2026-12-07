# Lugares de referencia

`ec-cantones.json` contiene un punto por cada uno de los **222 cantones** de Ecuador. Lo genera el sistema:

```bash
hazardcommons ingest ec-mdg-cantons --allow-inactive && hazardcommons process ec-mdg-cantons
hazardcommons locations export
```

- Códigos y nombres: *Organización Territorial Cantonal*, Ministerio de Gobierno del Ecuador (datos abiertos, CC-BY,
  límites DPA 2024).
- Coordenadas: **derivadas** por HazardCommons (punto dentro del polígono, convertido de UTM 17 Sur a WGS84). No son
  coordenadas oficiales.
