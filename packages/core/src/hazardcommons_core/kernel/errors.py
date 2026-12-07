"""Errores del kernel. Los mensajes dicen qué hacer, no solo qué falló."""


class KernelError(Exception):
    pass


class PortNotBoundError(KernelError, LookupError):
    pass


class DuplicateBindingError(KernelError):
    pass


class ConnectorNotFoundError(KernelError, LookupError):
    pass


class PluginNotFoundError(KernelError, LookupError):
    pass


class PluginLoadError(KernelError):
    pass


class IncompatiblePluginError(KernelError):
    pass
