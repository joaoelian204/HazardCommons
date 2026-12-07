"""Plugin `extraction-pypdf`: provee `DocumentTextExtractor`; reemplazable por un plugin de OCR sin tocar el core."""

from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import DocumentTextExtractor
from hazardcommons_extraction_pypdf.adapter import PypdfTextExtractor


class Plugin:
    name = "extraction-pypdf"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        max_pages = int(ctx.settings.get("max_pages", 200))
        ctx.bind(DocumentTextExtractor, lambda: PypdfTextExtractor(max_pages=max_pages))


plugin = Plugin()

__all__ = ["Plugin", "PypdfTextExtractor", "plugin"]
