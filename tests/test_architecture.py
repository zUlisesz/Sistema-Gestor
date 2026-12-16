"""Regla de capas: views -> services -> repositories -> database; models los usa cualquiera.

Cada capa solo importa la inmediata inferior (y models). `factory.py` y `main.py`
son la raiz de composicion y quedan fuera de la regla.
"""

import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAYERS = ["views", "services", "repositories", "database"]
PROJECT_PACKAGES = set(LAYERS) | {"models", "factory", "controllers"}
ALLOWED = {
    "views": {"views", "services", "models"},
    "services": {"services", "repositories", "models"},
    "repositories": {"repositories", "database", "models"},
    "database": {"database"},
    "models": {"models"},
}


def _imported_packages(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module]
        else:
            continue
        for name in names:
            top = name.split(".")[0]
            if top in PROJECT_PACKAGES:
                yield top


class LayerRulesTest(unittest.TestCase):
    def test_layers_only_import_downwards_one_level(self):
        violations = []
        for layer, allowed in ALLOWED.items():
            for path in (ROOT / layer).rglob("*.py"):
                for package in _imported_packages(path):
                    if package not in allowed:
                        violations.append(f"{path.relative_to(ROOT)} importa {package}")
        self.assertEqual(violations, [])

    def test_controllers_layer_is_gone(self):
        self.assertFalse((ROOT / "controllers").exists())


if __name__ == "__main__":
    unittest.main()
