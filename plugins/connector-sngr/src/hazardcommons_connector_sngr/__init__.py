"""Plugin `connector-sngr`: registra el índice de informes de situación de la SNGR y el lector de sus cifras; solo depende del core."""

from hazardcommons_connector_sngr.connector import SngrSituationReportsConnector
from hazardcommons_connector_sngr.figures import SngrFigureParser, parse_spanish_number
from hazardcommons_connector_sngr.titles import parse_title, quality_flags, report_links
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import ReportFigureParser, SourceCatalog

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
        ctx.bind(ReportFigureParser, SngrFigureParser)


plugin = Plugin()

__all__ = [
    "SOURCE_ID",
    "Plugin",
    "SngrFigureParser",
    "SngrSituationReportsConnector",
    "parse_spanish_number",
    "parse_title",
    "plugin",
    "quality_flags",
    "report_links",
]
