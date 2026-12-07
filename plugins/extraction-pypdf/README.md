# extraction-pypdf

**Provee:** `DocumentTextExtractor` · **Dependencias:** `hazardcommons-core`, `pypdf` · **Estado:** implementado y probado

Texto por página de documentos PDF con [pypdf](https://pypi.org/project/pypdf/). Rechaza contenido que no es PDF,
documentos demasiado largos (`max_pages`, por defecto 200) y PDF sin capa de texto (escaneados), que necesitarían un
plugin de OCR. Ese plugin puede reemplazar a este sin cambiar el core.
