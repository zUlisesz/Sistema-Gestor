"""Piezas de maquetacion: vista de ruta, barra superior y barra lateral."""

import flet as ft
from standard import Standard as stx


def top_bar(title, actions=()):
    """`ft.AppBar` del estandar: va en `ft.View(appbar=...)`, no en `controls`."""
    return stx.AppBar(
        title,
        actions=[*actions, stx.IconButton(ft.Icons.ACCOUNT_CIRCLE, "plain"), stx.DarkModeSwitch()],
    )


def Sidebar(controls):
    """Barra lateral de acciones (student/teacher)."""
    return stx.Surface(
        ft.Column(
            expand=True,
            controls=list(controls),
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        level=1,
        radius=0,
        width=240,
        padding=20,
    )


def page_view(controls, *, appbar=None, center=False, scroll=ft.ScrollMode.AUTO):
    """`ft.View` de una ruta con el fondo del tema."""
    return ft.View(
        route=ft.use_view_path(),
        appbar=appbar,
        controls=controls,
        padding=20,
        scroll=scroll,
        vertical_alignment=ft.MainAxisAlignment.CENTER if center else ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER if center else ft.CrossAxisAlignment.START,
    )
