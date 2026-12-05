"""Vista del profesor (ruta "/teacher")."""

import flet as ft
import Standard as stx

from controllers.teacher_controller import TeacherController

from .components import CourseCard, Sidebar, course_rows, page_view, top_bar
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

    rows = course_rows([CourseCard(c[1], c[0], key=c[0]) for c in courses], 5)

    sidebar = Sidebar([stx.Button("Cerrar sesión", "tonal", icon=ft.Icons.EXIT_TO_APP, on_click=logout)])
    content = ft.Container(
        stx.Card([*rows], heading="Tus clases", level=1),
        expand=True,
        padding=32,
    )
    return page_view(
        [ft.Row([sidebar, content], expand=True, vertical_alignment=ft.CrossAxisAlignment.START)],
        appbar=top_bar(f"{teacher.name} · id de profesor: {teacher.id}"),
    )
