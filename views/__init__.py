"""Vistas de la aplicacion Flet."""

import sys
from pathlib import Path

# El Estandar UI vive en `standard/Standard/` (en macOS `Standard/` y `standard/` serian la misma carpeta).
_STANDARD_DIR = str(Path(__file__).resolve().parent.parent / "standard")
if _STANDARD_DIR not in sys.path:
    sys.path.insert(0, _STANDARD_DIR)
