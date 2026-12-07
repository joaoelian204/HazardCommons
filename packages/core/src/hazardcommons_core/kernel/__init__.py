"""Microkernel de plugins: registro de puertos, carga y descarga."""

from hazardcommons_core.kernel.errors import (
    ConnectorNotFoundError,
    DuplicateBindingError,
    IncompatiblePluginError,
    KernelError,
    PluginLoadError,
    PluginNotFoundError,
    PortNotBoundError,
)
from hazardcommons_core.kernel.kernel import Kernel, PluginInfo
from hazardcommons_core.kernel.plugin import PLUGIN_API_VERSION, PLUGIN_ENTRY_POINT_GROUP, Plugin
from hazardcommons_core.kernel.registry import CORE_PROVIDER, Binding, PluginContext, Registry

__all__ = [
    "CORE_PROVIDER",
    "PLUGIN_API_VERSION",
    "PLUGIN_ENTRY_POINT_GROUP",
    "Binding",
    "ConnectorNotFoundError",
    "DuplicateBindingError",
    "IncompatiblePluginError",
    "Kernel",
    "KernelError",
    "Plugin",
    "PluginContext",
    "PluginInfo",
    "PluginLoadError",
    "PluginNotFoundError",
    "PortNotBoundError",
    "Registry",
]
