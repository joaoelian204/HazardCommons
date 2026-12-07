# Imagen de ejecución de HazardCommons: dependencias bloqueadas con uv.lock, sin herramientas de desarrollo, usuario sin privilegios.
FROM python:3.12-slim-bookworm AS runtime

COPY --from=ghcr.io/astral-sh/uv:0.12.21 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app
COPY . .
RUN uv sync --locked --no-dev \
    && useradd --uid 1000 --create-home hazard \
    && mkdir -p /app/data \
    && chown -R hazard:hazard /app/data

USER hazard
VOLUME ["/app/data"]
ENTRYPOINT ["hazardcommons"]
CMD ["--help"]
