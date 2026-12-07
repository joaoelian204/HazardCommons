## Qué cambia

<!-- Describe el cambio y por qué. Enlaza el issue si existe. -->

## Tipo de cambio

- [ ] Conector o fuente nueva (leí `docs/fuentes/onboarding.md`)
- [ ] Plugin tecnológico
- [ ] Core (requiere ADR si añade o cambia un puerto)
- [ ] Datos, esquema o contrato (documenté el cambio de versión)
- [ ] Documentación

## Checklist

- [ ] `uv run pytest` pasa.
- [ ] `uv run lint-imports` pasa (el core no importa tecnologías).
- [ ] `uv run ruff check .` y `uv run ruff format --check .` pasan.
- [ ] No se inventan valores: los faltantes siguen siendo `unknown`/`null`, nunca `0`.
- [ ] Se conserva la procedencia (ids originales, checksums, fuente).
- [ ] No se incluyen datos personales ni archivos de `data/`.
