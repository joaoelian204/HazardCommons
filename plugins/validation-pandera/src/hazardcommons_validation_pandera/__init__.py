"""Plugin ``validation-pandera``: provee ``Validator``."""

from hazardcommons_core.kernel import PLUGIN_API_VERSION, PluginContext
from hazardcommons_core.ports import Validator
from hazardcommons_validation_pandera.adapter import PanderaValidator


class Plugin:
    name = "validation-pandera"
    api_version = PLUGIN_API_VERSION

    def register(self, ctx: PluginContext) -> None:
        s = ctx.settings
        ctx.bind(
            Validator,
            lambda: PanderaValidator(strict=bool(s.get("strict", True))),
        )


plugin = Plugin()

__all__ = ["PanderaValidator", "Plugin", "plugin"]
