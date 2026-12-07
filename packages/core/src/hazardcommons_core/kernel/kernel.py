"""Microkernel: arranca, instala y desinstala plugins."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from hazardcommons_core.config.settings import KernelConfig
from hazardcommons_core.config.sources import InMemorySourceCatalog, load_sources
from hazardcommons_core.kernel.errors import (
    DuplicateBindingError,
    IncompatiblePluginError,
    PluginNotFoundError,
)
from hazardcommons_core.kernel.plugin import PLUGIN_API_VERSION, Plugin, discover, load
from hazardcommons_core.kernel.registry import CORE_PROVIDER, PluginContext, Registry
from hazardcommons_core.ports.catalog import SourceCatalog
from hazardcommons_core.ports.clock import Clock, SystemClock


@dataclass(frozen=True, slots=True)
class PluginInfo:
    name: str
    api_version: int
    origin: str


class Kernel:
    """Punto único de composición.

    El kernel enlaza por defecto solo lo que es Python estándar (``Clock``).
    Todo lo demás llega de plugins. ``uninstall`` deja el sistema como si el
    plugin nunca hubiera existido.
    """

    def __init__(self, registry: Registry | None = None) -> None:
        self.registry = registry or Registry()
        self._plugins: dict[str, PluginInfo] = {}
        self.registry.bind(Clock, SystemClock, provider=CORE_PROVIDER, replace=True)

    @classmethod
    def boot(cls, config: KernelConfig) -> Kernel:
        kernel = cls()
        if config.sources_path is not None:
            catalog = InMemorySourceCatalog(load_sources(config.sources_path))
            kernel.registry.bind(SourceCatalog, lambda: catalog, provider=CORE_PROVIDER, replace=True)

        available = discover()
        for name in config.resolve_enabled(available):
            if name not in available:
                raise PluginNotFoundError(
                    f"El plugin '{name}' está habilitado en la configuración pero no está "
                    f"instalado. Instalados: {', '.join(sorted(available)) or 'ninguno'}."
                )
            kernel.install(
                load(available[name]),
                settings=config.settings_for(name),
                origin=f"entry_point:{available[name].value}",
            )
        return kernel

    def install(
        self,
        plugin: Plugin,
        *,
        settings: Mapping[str, Any] | None = None,
        origin: str = "manual",
    ) -> None:
        if plugin.api_version != PLUGIN_API_VERSION:
            raise IncompatiblePluginError(
                f"'{plugin.name}' usa la API de plugins v{plugin.api_version}; el core espera v{PLUGIN_API_VERSION}."
            )
        if plugin.name in self._plugins or plugin.name == CORE_PROVIDER:
            raise DuplicateBindingError(f"Ya hay un plugin instalado con el nombre '{plugin.name}'.")

        ctx = PluginContext(plugin.name, MappingProxyType(dict(settings or {})), self.registry)
        try:
            plugin.register(ctx)
        except Exception:
            # Instalación atómica: si falla a medias, no deja enlaces huérfanos.
            self.registry.remove_provider(plugin.name)
            raise
        self._plugins[plugin.name] = PluginInfo(plugin.name, plugin.api_version, origin)

    def uninstall(self, name: str) -> None:
        if name not in self._plugins:
            raise PluginNotFoundError(f"No hay ningún plugin instalado llamado '{name}'.")
        self.registry.remove_provider(name)
        del self._plugins[name]

    @property
    def plugins(self) -> tuple[PluginInfo, ...]:
        return tuple(self._plugins.values())
