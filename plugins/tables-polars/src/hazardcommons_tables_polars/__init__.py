"""Plugin `tables-polars`: provee `TableStore` (Parquet + Zstandard)."""

from pathlib import Path

from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import TableStore
from hazardcommons_tables_polars.adapter import PolarsParquetTableStore


class Plugin:
    name = "tables-polars"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        settings = ctx.settings
        ctx.bind(
            TableStore,
            lambda: PolarsParquetTableStore(
                root=Path(settings.get("root", "data")),
                compression=settings.get("compression", "zstd"),
            ),
        )


plugin = Plugin()

__all__ = ["Plugin", "PolarsParquetTableStore", "plugin"]
