"""Plugin `connector-fdsn`: registra un conector FDSN por cada `source_id` listado en su configuración."""

from collections.abc import Callable
from datetime import timedelta

from hazardcommons_connector_fdsn.connector import FdsnTextConnector
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import SourceCatalog, SourceConnector


class FdsnConnectorPlugin:
    name = "connector-fdsn"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        window = timedelta(days=float(ctx.settings.get("window_days", 7)))
        max_results = int(ctx.settings.get("max_results", 20_000))
        for source_id in ctx.settings.get("sources", []):
            ctx.add_connector(source_id, self._factory(ctx, source_id, window, max_results))

    @staticmethod
    def _factory(
        ctx: PluginContext, source_id: str, window: timedelta, max_results: int
    ) -> Callable[[], SourceConnector]:
        def build_connector() -> SourceConnector:
            return FdsnTextConnector(ctx.resolve(SourceCatalog).get(source_id), window, max_results)

        return build_connector


plugin = FdsnConnectorPlugin()

__all__ = ["FdsnConnectorPlugin", "FdsnTextConnector", "plugin"]
