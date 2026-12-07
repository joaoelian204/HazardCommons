"""Plugin `connector-usgs`: registra el conector `usgs-earthquakes`; solo depende del core."""

from datetime import timedelta

from hazardcommons_connector_usgs.connector import SOURCE_ID, UsgsEarthquakeConnector
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import SourceCatalog


class UsgsConnectorPlugin:
    name = "connector-usgs"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        window = timedelta(days=float(ctx.settings.get("window_days", 7)))
        ctx.add_connector(
            SOURCE_ID,
            lambda: UsgsEarthquakeConnector(ctx.resolve(SourceCatalog).get(SOURCE_ID), window),
        )


plugin = UsgsConnectorPlugin()

__all__ = ["SOURCE_ID", "UsgsConnectorPlugin", "UsgsEarthquakeConnector", "plugin"]
