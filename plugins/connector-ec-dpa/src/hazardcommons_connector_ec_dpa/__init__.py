"""Plugin `connector-ec-dpa`: registra el conector de cantones de Ecuador; solo depende del core."""

from hazardcommons_connector_ec_dpa.connector import EcuadorCantonsConnector
from hazardcommons_connector_ec_dpa.geometry import representative_point
from hazardcommons_connector_ec_dpa.projection import utm_south_to_wgs84
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import SourceCatalog

SOURCE_ID = "ec-mdg-cantons"


class Plugin:
    name = "connector-ec-dpa"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        ctx.add_connector(SOURCE_ID, lambda: EcuadorCantonsConnector(ctx.resolve(SourceCatalog).get(SOURCE_ID)))


plugin = Plugin()

__all__ = ["SOURCE_ID", "EcuadorCantonsConnector", "Plugin", "plugin", "representative_point", "utm_south_to_wgs84"]
