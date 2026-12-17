"""Punto de entrada de la Flet app Sistema-Gestor."""

import flet as ft

from factory import build_services, init_database
from views.app import main as app_main


def main(page: ft.Page):
    services = build_services()  # uno por pagina: cada cliente web tiene su conexion
    page.on_close = lambda e: services.close()
    app_main(page, services)


if __name__ == "__main__":
    init_database()
    ft.run(main)
