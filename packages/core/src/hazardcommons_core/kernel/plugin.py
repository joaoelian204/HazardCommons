"""Contrato de plugin y descubrimiento por entry points."""

from __future__ import annotations

from importlib.metadata import EntryPoint, entry_points
from typing import Protocol, runtime_checkable

from hazardcommons_core.kernel.errors import PluginLoadError
from hazardcommons_core.kernel.registry import PluginContext

# Se incrementa solo ante cambios incompatibles del contrato Plugin/PluginContext.
PLUGIN_API_VERSION = 1
PLUGIN_ENTRY_POINT_GROUP = "hazardcommons.plugins"


@runtime_checkable
class Plugin(Protocol):
    """Un plugin declara qué puertos/conectores aporta. Nada más.

    Se publica en su ``pyproject.toml``::

        [project.entry-points."hazardcommons.plugins"]
        mi-plugin = "mi_paquete:plugin"
    """

    name: str
    api_version: int

    def register(self, ctx: PluginContext) -> None: ...


def discover() -> dict[str, EntryPoint]:
    return {ep.name: ep for ep in entry_points(group=PLUGIN_ENTRY_POINT_GROUP)}


def load(ep: EntryPoint) -> Plugin:
    try:
        obj = ep.load()
    except Exception as exc:
        raise PluginLoadError(f"No se pudo importar el plugin '{ep.name}' ({ep.value}): {exc}") from exc
    plugin = obj() if isinstance(obj, type) else obj
    if not isinstance(plugin, Plugin):
        raise PluginLoadError(f"'{ep.value}' no cumple el contrato Plugin (name, api_version, register).")
    if plugin.name != ep.name:
        raise PluginLoadError(
            f"El entry point '{ep.name}' apunta a un plugin llamado '{plugin.name}'; deben coincidir."
        )
    return plugin
