"""Vista del administrador (ruta "/admin")."""

import flet as ft

from controllers.admin_controller import AdminController
from controllers.course_controller import CourseController

from .components import CourseCard, course_rows, data_table, top_bar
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

    sheet = ft.BottomSheet(
        content=ft.Container(
            width=500,
            height=400,
            alignment=ft.Alignment.CENTER,
            padding=30,
            content=ft.Column(
                spacing=20,
                controls=[
                    ft.TextField(label="Nombre", width=300, value=name,
                                 on_change=lambda e: set_name(e.control.value)),
                    ft.TextField(label="Descripción", width=300, value=description,
                                 on_change=lambda e: set_description(e.control.value)),
                    ft.TextField(label="Cupo del curso", width=300, value=space,
                                 on_change=lambda e: set_space(e.control.value)),
                    ft.Dropdown(label="Carrera", width=300, value=career,
                                options=[ft.dropdown.Option(c) for c in CAREERS],
                                on_select=lambda e: set_career(e.control.value)),
                    ft.Button("Crear curso", elevation=10, width=300, on_click=create_course),
                ],
            ),
        ),
        dismissible=True,
        on_dismiss=close_sheet,
        elevation=10,
    )
    ft.use_dialog(sheet if sheet_open else None)

    def logout(e):
        session.logout(page)
        page.navigate("/")

    cards = [CourseCard(course_name, course_id) for course_id, course_name in courses]
    rows = course_rows(cards, 6)

    header = top_bar(
        f"{admin.name} \t\t id de administrador: {admin.id}",
        height=140,
        extra=ft.Row(
            controls=[
                ft.Button("Agregar curso", icon=ft.Icons.PERSON_ADD, on_click=lambda e: set_sheet_open(True),
                          style=ft.ButtonStyle(bgcolor="#1e40af", color="white")),
                ft.Button("Cerrar sesión", icon=ft.Icons.EXIT_TO_APP, on_click=logout,
                          style=ft.ButtonStyle(bgcolor="#1e40af", color="white")),
            ],
            alignment=ft.MainAxisAlignment.START,
            spacing=10,
        ),
    )

    content_layout = ft.Column(
        controls=[
            ft.Container(
                expand=True,
                width=1520,
                bgcolor="#ffffff",
                border_radius=ft.BorderRadius.only(top_left=20),
                padding=40,
                content=ft.Column(
                    controls=[ft.Text("Cursos", size=20, color="#1f2937", weight=ft.FontWeight.BOLD), *rows],
                    spacing=25,
                ),
            ),
            ft.Container(
                expand=True,
                width=1520,
                bgcolor="#ffffff",
                border_radius=ft.BorderRadius.only(top_right=20),
                padding=40,
                content=ft.Column(
                    controls=[
                        ft.Text("Usuarios", size=20, color="#1f2937", weight=ft.FontWeight.BOLD),
                        ft.Container(
                            expand=True,
                            content=ft.Column(
                                controls=[data_table(["ID", "Nombre", "Correo", "Rol"], users)],
                                scroll=ft.ScrollMode.AUTO,
                            ),
                            margin=ft.Margin.only(top=10),
                            padding=10,
                            bgcolor="#f9fafb",
                            border_radius=8,
                            border=ft.Border.all(1, "#e5e7eb"),
                        ),
                    ],
                    spacing=25,
                ),
            ),
        ],
        expand=True,
    )

    return ft.View(
        route=ft.use_view_path(),
        controls=[ft.Column(controls=[header, content_layout], expand=True)],
        vertical_alignment=ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.START,
        bgcolor="#f3f4f6",
    )
