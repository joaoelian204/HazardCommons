"""Registro de puertos y conectores. Instancias perezosas, una por enlace."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any, cast

from hazardcommons_core.kernel.errors import (
    ConnectorNotFoundError,
    DuplicateBindingError,
    PortNotBoundError,
)
from hazardcommons_core.ports.connector import SourceConnector

CORE_PROVIDER = "core"


@dataclass(frozen=True, slots=True)
class Binding:
    key: str
    provider: str
    factory: Callable[[], object]


def _port_key(port: type) -> str:
    return f"port:{port.__module__}.{port.__qualname__}"


def _connector_key(source_id: str) -> str:
    return f"connector:{source_id}"


class Registry:
    """Mapa puerto -> fábrica, con el proveedor (plugin) que la aportó.

    Saber qué plugin aportó cada enlace es lo que permite desacoplar un plugin
    completo de una vez con ``remove_provider``.
    """

    def __init__(self) -> None:
        self._bindings: dict[str, Binding] = {}
        self._instances: dict[str, object] = {}

    def bind[T](
        self,
        port: type[T],
        factory: Callable[[], T],
        *,
        provider: str,
        replace: bool = False,
    ) -> None:
        self._add(Binding(_port_key(port), provider, factory), replace=replace, label=port.__name__)

    def add_connector(self, source_id: str, factory: Callable[[], SourceConnector], *, provider: str) -> None:
        self._add(Binding(_connector_key(source_id), provider, factory), replace=False, label=source_id)

    def resolve[T](self, port: type[T]) -> T:
        key = _port_key(port)
        if key not in self._bindings:
            raise PortNotBoundError(
                f"Ningún plugin provee {port.__name__}. "
                "Instala y habilita un plugin que lo implemente (ver `hazardcommons plugins list`)."
            )
        return cast(T, self._instance(key))

    def is_bound(self, port: type) -> bool:
        return _port_key(port) in self._bindings

    def connector(self, source_id: str) -> SourceConnector:
        key = _connector_key(source_id)
        if key not in self._bindings:
            raise ConnectorNotFoundError(
                f"No hay conector para '{source_id}'. Conectores disponibles: "
                f"{', '.join(self.connector_ids()) or 'ninguno'}."
            )
        return cast(SourceConnector, self._instance(key))

    def connector_ids(self) -> tuple[str, ...]:
        prefix = _connector_key("")
        return tuple(sorted(k.removeprefix(prefix) for k in self._bindings if k.startswith(prefix)))

    def bindings(self) -> tuple[Binding, ...]:
        return tuple(self._bindings.values())

    def remove_provider(self, provider: str) -> int:
        """Elimina todos los enlaces de un proveedor. Devuelve cuántos quitó."""
        keys = [k for k, b in self._bindings.items() if b.provider == provider]
        for key in keys:
            del self._bindings[key]
            self._instances.pop(key, None)
        return len(keys)

    def _add(self, binding: Binding, *, replace: bool, label: str) -> None:
        existing = self._bindings.get(binding.key)
        if existing is not None and not replace:
            raise DuplicateBindingError(
                f"'{label}' ya lo provee '{existing.provider}'; '{binding.provider}' no puede "
                "registrarlo. Deshabilita uno de los dos plugins o usa replace=True."
            )
        self._bindings[binding.key] = binding
        self._instances.pop(binding.key, None)

    def _instance(self, key: str) -> Any:
        if key not in self._instances:
            self._instances[key] = self._bindings[key].factory()
        return self._instances[key]


@dataclass(frozen=True, slots=True)
class PluginContext:
    """Lo único que un plugin ve del kernel: su nombre, su configuración y el registro."""

    name: str
    settings: Mapping[str, Any]
    _registry: Registry

    def bind[T](self, port: type[T], factory: Callable[[], T], *, replace: bool = False) -> None:
        self._registry.bind(port, factory, provider=self.name, replace=replace)

    def add_connector(self, source_id: str, factory: Callable[[], SourceConnector]) -> None:
        self._registry.add_connector(source_id, factory, provider=self.name)

    def resolve[T](self, port: type[T]) -> T:
        """Para usar dentro de fábricas (resolución perezosa de dependencias)."""
        return self._registry.resolve(port)
