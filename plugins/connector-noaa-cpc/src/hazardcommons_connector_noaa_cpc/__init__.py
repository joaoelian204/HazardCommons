"""Plugin `connector-noaa-cpc`: registra el conector del índice ONI; solo depende del core."""

from hazardcommons_connector_noaa_cpc.connector import SERIES_ID, NoaaOniConnector, season_period
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import SourceCatalog

SOURCE_ID = "noaa-cpc-oni"


class Plugin:
    name = "connector-noaa-cpc"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        ctx.add_connector(SOURCE_ID, lambda: NoaaOniConnector(ctx.resolve(SourceCatalog).get(SOURCE_ID)))


plugin = Plugin()

__all__ = ["SERIES_ID", "SOURCE_ID", "NoaaOniConnector", "Plugin", "plugin", "season_period"]
