"""Rules about the code's structure, enforced as tests (see AGENTS.md)."""

import ast
from pathlib import Path

CORE = Path(__file__).resolve().parent.parent / "src" / "radarsim" / "core"
FORBIDDEN_IN_CORE = ("PySide6", "PyQt5", "PyQt6", "pyqtgraph", "matplotlib", "radarsim.ui")


def _imports(path: Path):
    tree = ast.parse(path.read_text(), filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, node.lineno
        elif isinstance(node, ast.ImportFrom) and node.module:
            yield node.module, node.lineno


def test_core_never_imports_ui_code():
    bad = [
        f"{p.relative_to(CORE.parent)}:{line} imports {name}"
        for p in CORE.rglob("*.py")
        for name, line in _imports(p)
        if name.startswith(FORBIDDEN_IN_CORE)
    ]
    assert not bad, "the core must stay UI-free:\n" + "\n".join(bad)


def test_core_uses_no_global_random_state():
    """Randomness goes through a seeded numpy Generator passed in, so runs replay exactly."""
    bad = []
    for p in CORE.rglob("*.py"):
        for node in ast.walk(ast.parse(p.read_text())):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Attribute):
                # np.random.<fn> other than default_rng / Generator
                if (node.value.attr == "random" and node.attr not in ("default_rng", "Generator")):
                    bad.append(f"{p.relative_to(CORE.parent)}:{node.lineno} np.random.{node.attr}")
            if isinstance(node, ast.Import) and any(a.name == "random" for a in node.names):
                bad.append(f"{p.relative_to(CORE.parent)}:{node.lineno} import random")
    assert not bad, "use a seeded numpy Generator instead:\n" + "\n".join(bad)
