"""Plugin `query-duckdb`: provee `QueryEngine` con vistas configurables sobre Parquet."""

from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import QueryEngine
from hazardcommons_query_duckdb.adapter import DuckDBQueryEngine

DEFAULT_VIEWS = {
    "physical_events": "data/gold/latest/physical-events/*.parquet",
    "silver_physical_events": "data/silver/physical-events/**/*.parquet",
}


class Plugin:
    name = "query-duckdb"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        settings = ctx.settings
        ctx.bind(
            QueryEngine,
            lambda: DuckDBQueryEngine(
                database=settings.get("database", ":memory:"),
                read_only=bool(settings.get("read_only", True)),
                views=settings.get("views", DEFAULT_VIEWS),
            ),
        )


plugin = Plugin()

__all__ = ["DuckDBQueryEngine", "Plugin", "plugin"]
