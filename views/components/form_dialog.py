"""Dialogo con formulario."""

import flet as ft
from standard import Standard as stx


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
