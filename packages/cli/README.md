# hazardcommons-cli

Adaptador de entrada: traduce comandos de terminal a casos de uso del core.
No contiene lógica de negocio. Se podría sustituir por una API o un servidor MCP
sin tocar el core.

| Comando | Estado |
|---|---|
| `hazardcommons plugins list` | ✅ muestra plugins acoplados y qué puerto provee cada uno |
| `hazardcommons sources validate` | ✅ revisa el registro de fuentes contra el checklist de onboarding |
| `hazardcommons ingest <source_id>` | 🟡 el caso de uso funciona; falta el conector real |
| `hazardcommons process`, `build`, `catalog show` | ⏳ fase 1 |
