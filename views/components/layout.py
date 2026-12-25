"""Piezas de maquetacion: vista de ruta, barra superior y barra lateral."""

import flet as ft
from standard import Standard as stx


def top_bar(title, actions=()):
    """`ft.AppBar` del estandar: va en `ft.View(appbar=...)`, no en `controls`."""
    items = [*actions, stx.IconButton(ft.Icons.ACCOUNT_CIRCLE, "plain"), stx.DarkModeSwitch()]
    return stx.AppBar(
        title = title, 
        actions=[ft.Row(items, spacing=12, tight=True)]
    )

def Sidebar(controls, footer=()):
    """Barra lateral a todo el alto: `controls` arriba y `footer` anclado abajo."""
    return stx.Surface(
        ft.Column(
            [*controls, ft.Container(expand=True), *footer],
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        level=1,
        width=288,
        padding=16,
    )


def sidebar_view(sidebar, content, *, appbar=None):
    """`ft.View` con barra lateral fija; solo el contenido hace scroll."""
    body = ft.Column(
        controls = [ft.Container(content, padding=20)],
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )
    row = ft.Row(
        [ft.Container(sidebar, padding=ft.Padding.only(left=20, top=20, bottom=20)), body],
        spacing=0,
        expand=True,
        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
    )
    return page_view([row], appbar=appbar, scroll=None, padding=0)


def page_view(controls, *, appbar=None, center=False, scroll=ft.ScrollMode.AUTO, padding=20):
    """`ft.View` de una ruta con el fondo del tema."""
    return ft.View(
        route=ft.use_view_path(),
        appbar=appbar,
        controls=controls,
        padding=padding,
        scroll=scroll,
        vertical_alignment=ft.MainAxisAlignment.CENTER if center else ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER if center else ft.CrossAxisAlignment.START,
    )
