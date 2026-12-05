"""Vista del profesor (ruta "/teacher")."""

import flet as ft

from controllers.teacher_controller import TeacherController

from .components import CourseCard, course_rows, top_bar
from . import session


@ft.component
def TeacherView():
    teacher = session.get_user(ft.context.page)
    tctrl = ft.use_memo(TeacherController, [])
    page = ft.context.page
    courses = ft.use_memo(lambda: tctrl.get_my_info_courses(teacher.id) or [], [teacher.id])

    def logout(e):
        session.logout(page)
        page.navigate("/")

    rows = course_rows([CourseCard(c[1], c[0]) for c in courses], 5)

    sidebar = ft.Container(
        width=200,
        bgcolor="#1e40af",
        padding=20,
        content=ft.Column(
            controls=[
                ft.Button("Cerrar sesión", icon=ft.Icons.EXIT_TO_APP,
                          style=ft.ButtonStyle(bgcolor="#1e40af", color="white"), on_click=logout),
            ],
            spacing=30,
        ),
    )

    content_layout = ft.Row(
        controls=[
            sidebar,
            ft.Container(
                expand=True,
                bgcolor="#ffffff",
                border_radius=ft.BorderRadius.only(top_left=20),
                padding=50,
                content=ft.Column(
                    controls=[ft.Text("Tus clases", size=20, color="#1f2937", weight=ft.FontWeight.BOLD), *rows],
                    spacing=25,
                ),
            ),
        ],
        expand=True,
    )

    return ft.View(
        route=ft.use_view_path(),
        controls=[
            ft.Column(
                controls=[top_bar(f"{teacher.name} \t\t id de profesor: {teacher.id}"), content_layout],
                expand=True,
            )
        ],
        vertical_alignment=ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.START,
        bgcolor="#f3f4f6",
    )
