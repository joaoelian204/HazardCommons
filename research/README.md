# Consultas de investigación reproducibles

Cada archivo `.sql` es una consulta versionada sobre la **última release** (`data/gold/latest`), a través de las
vistas que expone el plugin `query-duckdb`. Ejecutarlas todas:

```bash
PATH="$PWD/.venv/bin:$PATH" bash scripts/research.sh       # local
docker compose run --rm research                            # Docker
```

Una consulta sobre un dataset que la release aún no tiene (por ejemplo, sin revisiones humanas) se omite con un aviso.
Para reproducir un resultado, cita la release con `hazardcommons cite` y guarda el archivo `.sql` usado.
