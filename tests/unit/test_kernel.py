import pytest

from hazardcommons_core.kernel import (
    PLUGIN_API_VERSION,
    DuplicateBindingError,
    IncompatiblePluginError,
    Kernel,
    PluginContext,
    PortNotBoundError,
)
from hazardcommons_core.ports import Clock, HttpClient
from tests.conftest import FakeHttp, FixedClock


class HttpPlugin:
    api_version = PLUGIN_API_VERSION

    def __init__(self, name: str = "fake-http") -> None:
        self.name = name

    def register(self, ctx: PluginContext) -> None:
        ctx.bind(HttpClient, FakeHttp)


def test_core_binds_only_stdlib_clock_by_default() -> None:
    kernel = Kernel()
    assert isinstance(kernel.registry.resolve(Clock), Clock)
    assert not kernel.registry.is_bound(HttpClient)


def test_install_and_resolve_plugin() -> None:
    kernel = Kernel()
    kernel.install(HttpPlugin())
    assert isinstance(kernel.registry.resolve(HttpClient), FakeHttp)


def test_resolve_returns_same_instance() -> None:
    kernel = Kernel()
    kernel.install(HttpPlugin())
    assert kernel.registry.resolve(HttpClient) is kernel.registry.resolve(HttpClient)


def test_uninstall_removes_every_binding_of_the_plugin() -> None:
    kernel = Kernel()
    kernel.install(HttpPlugin())
    kernel.uninstall("fake-http")
    with pytest.raises(PortNotBoundError):
        kernel.registry.resolve(HttpClient)
    assert kernel.plugins == ()


def test_two_plugins_cannot_silently_provide_the_same_port() -> None:
    kernel = Kernel()
    kernel.install(HttpPlugin("a"))
    with pytest.raises(DuplicateBindingError):
        kernel.install(HttpPlugin("b"))
    # La instalación fallida no deja rastros.
    assert [p.name for p in kernel.plugins] == ["a"]


def test_plugin_may_replace_core_default_explicitly() -> None:
    class ClockPlugin:
        name = "fixed-clock"
        api_version = PLUGIN_API_VERSION

        def register(self, ctx: PluginContext) -> None:
            ctx.bind(Clock, FixedClock, replace=True)

    kernel = Kernel()
    kernel.install(ClockPlugin())
    assert isinstance(kernel.registry.resolve(Clock), FixedClock)


def test_incompatible_api_version_is_rejected() -> None:
    plugin = HttpPlugin()
    plugin.api_version = PLUGIN_API_VERSION + 1
    with pytest.raises(IncompatiblePluginError):
        Kernel().install(plugin)


def test_failed_register_leaves_no_orphan_bindings() -> None:
    class Broken:
        name = "broken"
        api_version = PLUGIN_API_VERSION

        def register(self, ctx: PluginContext) -> None:
            ctx.bind(HttpClient, FakeHttp)
            raise RuntimeError("boom")

    kernel = Kernel()
    with pytest.raises(RuntimeError):
        kernel.install(Broken())
    assert not kernel.registry.is_bound(HttpClient)
