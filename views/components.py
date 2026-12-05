"""Componentes declarativos compartidos entre vistas (construidos con el Estandar UI)."""

import flet as ft
import Standard as stx


@ft.component
def CourseCard(name: str, course_id):
    page = ft.context.page
    return stx.Surface(
        stx.Display(name, 16, text_align=ft.TextAlign.CENTER),
        level=1,
        radius=stx.R_TILE,
        bgcolor=stx.ACCENT_SOFT,
        width=200,
        height=200,
        alignment=ft.Alignment.CENTER,
        ink=True,
        on_click=lambda e: page.navigate(f"/course/{course_id}"),
    )


def course_rows(cards, per_row):
    """Reparte tarjetas en filas de `per_row`."""
    return [
        ft.Row(controls=cards[i:i + per_row], spacing=24, wrap=True)
        for i in range(0, len(cards), per_row)
    ] or [ft.Row(controls=[], spacing=24)]


def top_bar(title, actions=()):
    """`ft.AppBar` del estandar: va en `ft.View(appbar=...)`, no en `controls`."""
    return stx.AppBar(
        title,
        actions=[*actions, stx.IconButton(ft.Icons.ACCOUNT_CIRCLE, "plain"), stx.DarkModeSwitch()],
    )


def data_table(columns, rows):
    """Tabla del estandar. `columns` son etiquetas; `rows`, secuencias de valores."""
    keys = [f"c{i}" for i in range(len(columns))]
    return stx.DataTable(
        [stx.TableColumn(k, label) for k, label in zip(keys, columns)],
        [{k: str(v) for k, v in zip(keys, row)} for row in rows],
    )


def Sidebar(controls):
    """Barra lateral de acciones (student/teacher)."""
    return stx.Surface(
        ft.Column(controls=list(controls), spacing=16, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        level=1,
        radius=0,
        width=240,
        padding=20,
    )


def form_dialog(heading, controls, actions=(), on_dismiss=None, width=400):
    """`ft.AlertDialog` con formulario (el `stx.Modal` solo admite un mensaje de texto)."""
    rows = [stx.Display(heading, 24), *controls]
    if actions:
        rows.append(ft.Row(list(actions), alignment=ft.MainAxisAlignment.END, spacing=10))
    return ft.AlertDialog(
        content=ft.Container(ft.Column(rows, spacing=16, tight=True), width=width),
        content_padding=24,
        on_dismiss=on_dismiss,
    )


def page_view(controls, *, appbar=None, center=False, scroll=ft.ScrollMode.AUTO):
    """`ft.View` de una ruta con el fondo del tema."""
    return ft.View(
        route=ft.use_view_path(),
        appbar=appbar,
        controls=controls,
        padding=0,
        scroll=scroll,
        vertical_alignment=ft.MainAxisAlignment.CENTER if center else ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER if center else ft.CrossAxisAlignment.START,
    )
