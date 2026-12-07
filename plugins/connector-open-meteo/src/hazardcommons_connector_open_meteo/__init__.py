"""Plugin `connector-open-meteo`: un conector por fuente configurada (variable diaria) sobre los mismos lugares.

Los lugares se declaran en línea (`locations`) y/o en un archivo JSON (`locations_file`, p. ej. los cantones exportados).
"""

import json
from collections.abc import Callable, Mapping
from pathlib import Path

from hazardcommons_connector_open_meteo.connector import Location, OpenMeteoDailyConnector
from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import SourceCatalog, SourceConnector


class Plugin:
    name = "connector-open-meteo"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        locations_file = ctx.settings.get("locations_file")
        file_locations = json.loads(Path(locations_file).read_text(encoding="utf-8")) if locations_file else []
        locations = tuple(Location.from_settings(raw) for raw in [*ctx.settings.get("locations", []), *file_locations])
        variable_by_source: Mapping[str, str] = ctx.settings.get("variables", {})
        for source_id, variable in variable_by_source.items():
            ctx.add_connector(source_id, self._factory(ctx, source_id, variable, locations))

    @staticmethod
    def _factory(
        ctx: PluginContext, source_id: str, variable: str, locations: tuple[Location, ...]
    ) -> Callable[[], SourceConnector]:
        def build_connector() -> SourceConnector:
            return OpenMeteoDailyConnector(ctx.resolve(SourceCatalog).get(source_id), variable, locations)

        return build_connector


plugin = Plugin()

__all__ = ["Location", "OpenMeteoDailyConnector", "Plugin", "plugin"]
