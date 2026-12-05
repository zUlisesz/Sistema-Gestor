"""Punto de entrada de la Flet app Sistema-Gestor."""

import flet as ft

from services.seed import seed_default_database
from views.app import main


if __name__ == "__main__":
    seed_default_database()
    ft.run(main)
