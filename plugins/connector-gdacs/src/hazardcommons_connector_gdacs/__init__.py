"""Plugin `connector-gdacs`: registra el conector `gdacs-events` para el país configurado; solo depende del core."""

from hazardcommons_connector_gdacs.connector import TAXONOMY_BY_EVENT_TYPE, GdacsEventsConnector
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import SourceCatalog

SOURCE_ID = "gdacs-events"


class Plugin:
    name = "connector-gdacs"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        country = str(ctx.settings.get("country", "Ecuador"))
        ctx.add_connector(SOURCE_ID, lambda: GdacsEventsConnector(ctx.resolve(SourceCatalog).get(SOURCE_ID), country))


plugin = Plugin()

__all__ = ["SOURCE_ID", "TAXONOMY_BY_EVENT_TYPE", "GdacsEventsConnector", "Plugin", "plugin"]
