"""Cabecera de la vista de curso."""

import flet as ft
from standard import Standard as stx


def CourseHeader(course, teacher_label, on_back, on_notice=None):
    """Nombre, descripcion y docente; `on_notice` muestra el boton «Enviar aviso»."""
    buttons = [stx.Button("Volver", "secondary", icon=ft.Icons.ARROW_BACK, on_click=on_back)]
    buttons.append(
        stx.Button("Enviar aviso", "elevated", icon=ft.Icons.MESSAGE, on_click=on_notice)
        if on_notice
        else ft.Container()
    )
    return stx.Surface(
        ft.Row(
            [
                ft.Column(
                    [
                        stx.Display(f"Curso: {course.name}", 24, stx.ON_HERO),
                        stx.Text(f"Descripción: {course.description}", 16, stx.ON_HERO),
                        stx.Text(f"Docente: {teacher_label}", 16, stx.ON_HERO),
                    ],
                    spacing=8,
                    expand=True,
                ),
                ft.Column(buttons, spacing=10),
            ],
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
        bgcolor=stx.HERO,
    )
