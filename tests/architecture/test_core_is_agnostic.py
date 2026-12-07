"""El core solo puede importar la stdlib y a sí mismo. Complementa a import-linter."""

import ast
import sys
import tomllib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
CORE = REPO / "packages" / "core" / "src" / "hazardcommons_core"
PLUGINS = REPO / "plugins"


def _top_level_imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


@pytest.mark.parametrize("path", sorted(CORE.rglob("*.py")), ids=lambda p: str(p.relative_to(CORE)))
def test_core_imports_only_stdlib(path: Path) -> None:
    allowed = set(sys.stdlib_module_names) | {"__future__", "hazardcommons_core"}
    assert _top_level_imports(path) <= allowed


@pytest.mark.parametrize("plugin_dir", sorted(p for p in PLUGINS.iterdir() if p.is_dir()), ids=lambda p: p.name)
def test_plugins_do_not_import_each_other(plugin_dir: Path) -> None:
    own = "hazardcommons_" + plugin_dir.name.replace("-", "_")
    for path in plugin_dir.rglob("*.py"):
        foreign = {
            name
            for name in _top_level_imports(path)
            if name.startswith("hazardcommons_") and name not in {own, "hazardcommons_core"}
        }
        assert not foreign, f"{path} importa {foreign}"


def test_core_declares_no_runtime_dependencies() -> None:
    data = tomllib.loads((REPO / "packages" / "core" / "pyproject.toml").read_text(encoding="utf-8"))
    assert data["project"]["dependencies"] == []
