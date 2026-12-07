"""Plugin `matching-spatiotemporal`: provee `EventMatcher`; solo depende del core."""

from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import EventMatcher
from hazardcommons_matching_spatiotemporal.matcher import SpatiotemporalMatcher, haversine_km


class Plugin:
    name = "matching-spatiotemporal"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        ctx.bind(EventMatcher, SpatiotemporalMatcher)


plugin = Plugin()

__all__ = ["Plugin", "SpatiotemporalMatcher", "haversine_km", "plugin"]
