# Contribuir a HazardCommons

¡Gracias por tu interés en contribuir! Se aceptan reportes de errores, revisiones de fuentes,
mejoras de documentación y código.

## Preparar el entorno

Se requiere Python 3.12 o posterior y [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/joaoelian204/HazardCommons.git
cd HazardCommons
uv sync
```

## Antes de abrir un pull request

Ejecuta los mismos controles principales que CI:

```bash
uv run pytest
uv run lint-imports
uv run ruff check .
uv run ruff format --check .
uv run --group docs mkdocs build --strict
```

Usa la [plantilla de pull request](.github/pull_request_template.md), describe el motivo del cambio
y añade pruebas para las transformaciones de datos. No incluyas datos descargados, secretos ni
información personal en commits, fixtures o issues.

Guías detalladas:

- [Principios y guía de contribución](docs/comunidad/contribuir.md)
- [Onboarding de una fuente](docs/fuentes/onboarding.md)
- [Arquitectura y plugins](docs/arquitectura/vision-general.md)
- [Política de seguridad](SECURITY.md): reporta vulnerabilidades de forma privada, no en un issue público.
