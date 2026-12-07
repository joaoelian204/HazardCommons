"""Plugin ``http-httpx``: provee ``HttpClient``."""

from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import HttpClient
from hazardcommons_http_httpx.adapter import HttpxClient


class Plugin:
    name = "http-httpx"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        s = ctx.settings
        ctx.bind(
            HttpClient,
            lambda: HttpxClient(
                user_agent=s.get("user_agent", "HazardCommons/0.1"),
                timeout_seconds=float(s.get("timeout_seconds", 30)),
                max_retries=int(s.get("max_retries", 3)),
                max_response_bytes=int(s.get("max_response_bytes", 200_000_000)),
            ),
        )


plugin = Plugin()

__all__ = ["HttpxClient", "Plugin", "plugin"]
