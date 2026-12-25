"""Vista del administrador (ruta "/admin")."""

import flet as ft
from standard import Standard as stx

from .. import session
from ..components import CourseCard, course_rows, data_table, form_dialog, page_view, top_bar
from ..constants import CAREERS


@ft.component
def AdminView():
    page = ft.context.page
    admin = session.get_user(page)
    services = session.get_services(page)
    refresh, set_refresh = ft.use_state(0)
    sheet_open, set_sheet_open = ft.use_state(False)
    name, set_name = ft.use_state("")
    description, set_description = ft.use_state("")
    space, set_space = ft.use_state("")
    career, set_career = ft.use_state(None)

    courses = ft.use_memo(lambda: services.course.summaries(), [refresh])
    users = ft.use_memo(lambda: services.admin.all_users(), [refresh])

    def close_sheet(e=None):
        set_sheet_open(False)
        set_name("")
        set_description("")
        set_space("")
        set_career(None)

    def create_course(e):
        if services.admin.create_course(name, description, space, career):
            set_refresh(refresh + 1)
            close_sheet()

    ft.use_dialog(
        form_dialog(
            "Agregar curso",
            [
                stx.Input("Nombre", name, on_change=set_name),
                stx.Input("Descripción", description, on_change=set_description),
                stx.Input("Cupo del curso", space, on_change=set_space),
                stx.Select("Carrera", CAREERS, career, set_career),
            ],
            actions=[
                stx.Button("Cancelar", "ghost", on_click=close_sheet),
                stx.Button("Crear curso", on_click=create_course),
            ],
            on_dismiss=close_sheet,
        )
        if sheet_open
        else None
    )

    def logout(e):
        session.logout(page)
        page.navigate("/")

    rows = course_rows([CourseCard(course_name, course_id, key=course_id) for course_id, course_name in courses], 6)

    appbar = top_bar(
        f"{admin.name} · id de administrador: {admin.id}",
        actions=[
            stx.Button("Agregar curso", "tonal", icon=ft.Icons.ADD, on_click=lambda e: set_sheet_open(True)),
            stx.Button("Cerrar sesión", "ghost", icon=ft.Icons.EXIT_TO_APP, on_click=logout),
        ],
    )
    content = ft.Column(
        [
            stx.Card([*rows], heading="Cursos", level=1),
            stx.Card(
                ft.Column([data_table(["ID", "Nombre", "Correo", "Rol"], users)], scroll=ft.ScrollMode.AUTO, height=360),
                heading="Usuarios",
                level=1,
            ),
        ],
        spacing=24,
    )
    return page_view([ft.Container(content, padding=20)], appbar=appbar, padding=0)
