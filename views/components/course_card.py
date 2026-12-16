"""Tarjeta de curso y su reparto en filas."""

import flet as ft
from standard import Standard as stx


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
