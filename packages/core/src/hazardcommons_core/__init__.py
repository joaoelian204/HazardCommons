"""HazardCommons core: dominio, puertos y kernel de plugins.

El core no importa ninguna librería de terceros. Toda tecnología concreta
(HTTP, Parquet, DuckDB, validación tabular, CLI) vive en plugins que se
acoplan y desacoplan mediante el kernel.
"""

from hazardcommons_core.kernel import PLUGIN_API_VERSION, Kernel, PluginContext, Registry

__version__ = "0.1.0.dev0"

__all__ = ["PLUGIN_API_VERSION", "Kernel", "PluginContext", "Registry", "__version__"]
