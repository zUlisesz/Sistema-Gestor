"""Componentes declarativos compartidos entre vistas."""

import flet as ft

SIDEBAR_BUTTON = dict(style=ft.ButtonStyle(bgcolor="#1e40af", color="white"))


def rounded_style(bgcolor="#1e40af"):
    return ft.ButtonStyle(bgcolor=bgcolor, color="white", shape=ft.RoundedRectangleBorder(radius=10))


@ft.component
def CourseCard(name: str, course_id):
    return ft.Container(
        width=200,
        height=200,
        bgcolor="#e0e7ff",
        ink=True,
        on_click=lambda e: ft.context.page.navigate(f"/course/{course_id}"),
        border_radius=10,
        alignment=ft.Alignment.CENTER,
        content=ft.Text(name, size=16, weight=ft.FontWeight.BOLD),
        padding=10,
        margin=5,
    )


def course_rows(cards, per_row):
    """Reparte tarjetas en filas de `per_row`."""
    return [
        ft.Row(controls=cards[i:i + per_row], spacing=32)
        for i in range(0, len(cards), per_row)
    ] or [ft.Row(controls=[], spacing=32)]


def top_bar(title, height=120, extra=None):
    row = ft.Row(
        [
            ft.Text(title, color=ft.Colors.WHITE, size=30, weight=ft.FontWeight.BOLD),
            ft.Container(expand=True),
            ft.IconButton(icon=ft.Icons.ACCOUNT_CIRCLE, icon_color=ft.Colors.WHITE, icon_size=60),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        expand=True,
    )
    content = row if extra is None else ft.Column(controls=[row, extra], spacing=10)
    return ft.Container(
        height=height,
        bgcolor="#2563eb",
        padding=ft.Padding.symmetric(horizontal=20, vertical=20 if extra is not None else 0),
        content=content,
    )


def data_table(columns, rows, heading_height=None):
    kwargs = {"heading_row_height": heading_height} if heading_height else {}
    return ft.DataTable(
        heading_row_color="#1e40af",
        horizontal_lines=ft.border.BorderSide(1, "#e5e7eb"),
        vertical_lines=ft.border.BorderSide(1, "#e5e7eb"),
        border_radius=8,
        columns=[
            ft.DataColumn(ft.Text(c, color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD))
            for c in columns
        ],
        rows=[
            ft.DataRow(cells=[ft.DataCell(ft.Text(str(v))) for v in row])
            for row in rows
        ],
        **kwargs,
    )
