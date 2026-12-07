# storage-filesystem

**Provee:** `ArtifactStore` · **Dependencias:** solo `hazardcommons-core` · **Estado:** implementado

Capa bronze inmutable y direccionada por contenido sobre disco local.

- Los bytes originales se guardan una sola vez por SHA-256 y no se reescriben.
- Cada recuperación deja un JSON de metadatos propio. Si ya existe, se rechaza.
- Con `retain_content=False` solo se guardan metadatos y checksum, para fuentes que no permiten retención.
- `get()` vuelve a verificar el checksum antes de devolver los bytes.

```toml
[plugins.settings.storage-filesystem]
root = "data"
```

Para reemplazarlo (por ejemplo, con almacenamiento de objetos), crea un plugin que
también provea `ArtifactStore`, pase `tests/contracts/artifact_store.py` y
deshabilita este.
