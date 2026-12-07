"""Configuración del kernel (hazardcommons.toml), leída con ``tomllib`` de la stdlib."""

from __future__ import annotations

import tomllib
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ALL_PLUGINS = "*"


@dataclass(frozen=True, slots=True)
class KernelConfig:
    """Qué plugins se acoplan y con qué ajustes.

    ``enabled = ["*"]`` acopla todo lo instalado; ``disabled`` desacopla sin
    desinstalar. Ver docs/arquitectura/plugins.md.
    """

    enabled: tuple[str, ...] = (ALL_PLUGINS,)
    disabled: frozenset[str] = frozenset()
    settings: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    sources_path: Path | None = None
    pipeline: Mapping[str, Any] = field(default_factory=dict)
    pipeline_version: str = "dev"
    schema_version: str = "0.1.0"

    def resolve_enabled(self, available: Iterable[str]) -> list[str]:
        names = sorted(available) if ALL_PLUGINS in self.enabled else list(self.enabled)
        return [name for name in names if name not in self.disabled]

    def settings_for(self, plugin_name: str) -> Mapping[str, Any]:
        return self.settings.get(plugin_name, {})

    @classmethod
    def from_toml(cls, path: Path) -> KernelConfig:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        core = data.get("core", {})
        plugins = data.get("plugins", {})
        sources = core.get("sources")
        pipeline_file = core.get("pipeline")
        pipeline = tomllib.loads((path.parent / pipeline_file).read_text(encoding="utf-8")) if pipeline_file else {}
        return cls(
            enabled=tuple(plugins.get("enabled", [ALL_PLUGINS])),
            disabled=frozenset(plugins.get("disabled", [])),
            settings=plugins.get("settings", {}),
            sources_path=(path.parent / sources) if sources else None,
            pipeline=pipeline,
            pipeline_version=core.get("pipeline_version", "dev"),
            schema_version=core.get("schema_version", "0.1.0"),
        )
