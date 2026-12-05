"""Vista del administrador (ruta "/admin")."""

import flet as ft
import Standard as stx

from controllers.admin_controller import AdminController
from controllers.course_controller import CourseController

from .components import CourseCard, course_rows, data_table, form_dialog, page_view, top_bar
from . import session

CAREERS = ["Ciencias de la computación", "Ciencia de datos", "Tecnologías de la información"]


@ft.component
def AdminView():
    admin = session.get_user(ft.context.page)
    cc = ft.use_memo(CourseController, [])
    actrl = ft.use_memo(AdminController, [])
    refresh, set_refresh = ft.use_state(0)
    sheet_open, set_sheet_open = ft.use_state(False)
    name, set_name = ft.use_state("")
    description, set_description = ft.use_state("")
    space, set_space = ft.use_state("")
    career, set_career = ft.use_state(None)
    page = ft.context.page

    courses = ft.use_memo(lambda: cc.summaries(), [refresh])
    users = ft.use_memo(lambda: actrl.get_all(), [refresh])

    def close_sheet(e=None):
        set_sheet_open(False)
        set_name("")
        set_description("")
        set_space("")
        set_career(None)

    def create_course(e):
        try:
            space_value = int(space.strip())
        except ValueError:
            return
        if name.strip() and description.strip() and space_value > 0 and career:
            cc.make_course(name.strip(), description.strip(), space_value, career)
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
    return page_view([ft.Container(content, padding=32)], appbar=appbar)
