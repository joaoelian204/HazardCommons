"""Plugin `connector-sngr`: registra el índice de informes de situación de la SNGR; solo depende del core."""

from hazardcommons_connector_sngr.connector import SngrSituationReportsConnector
from hazardcommons_connector_sngr.titles import parse_title, quality_flags, report_links
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import SourceCatalog

SOURCE_ID = "sngr-situation-reports"
DEFAULT_SEARCH_TERMS = ("SITREP",)


class Plugin:
    name = "connector-sngr"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        search_terms = tuple(ctx.settings.get("search_terms", DEFAULT_SEARCH_TERMS))
        ctx.add_connector(
            SOURCE_ID, lambda: SngrSituationReportsConnector(ctx.resolve(SourceCatalog).get(SOURCE_ID), search_terms)
        )


plugin = Plugin()

__all__ = [
    "SOURCE_ID",
    "Plugin",
    "SngrSituationReportsConnector",
    "parse_title",
    "plugin",
    "quality_flags",
    "report_links",
]
