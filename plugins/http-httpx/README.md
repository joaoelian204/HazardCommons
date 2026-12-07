# http-httpx

**Provee:** `HttpClient` · **Dependencias:** `hazardcommons-core`, `httpx>=0.27` · **Estado:** implementado y probado

Adaptador para cliente HTTP con timeouts, reintentos acotados y límite de tamaño.

## Configuración

```toml
[plugins.settings.http-httpx]
user_agent = "HazardCommons/0.1 (+https://github.com/joaoelian204/HazardCommons)"
timeout_seconds = 30
max_retries = 3
max_response_bytes = 200000000
```

## Desacoplar o reemplazar

- Deshabilitar sin desinstalar: añade `"http-httpx"` a `plugins.disabled` en `hazardcommons.toml`.
- Eliminar: quítalo de `dependencies` en el `pyproject.toml` raíz y ejecuta `uv sync`.
- Reemplazar: cualquier plugin que provea `HttpClient` y pase los tests de `tests/contracts/` sirve.
