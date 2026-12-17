"""Vista del profesor (ruta "/teacher")."""

import flet as ft
from standard import Standard as stx

from .. import session
from ..components import CourseCard, Sidebar, course_rows, page_view, top_bar

@ft.component
def TeacherView():
    page = ft.context.page
    teacher = session.get_user(page)
    teachers = session.get_services(page).teacher
    courses = ft.use_memo(lambda: teachers.my_courses(teacher.id) or [], [teacher.id])

    def logout(e):
        session.logout(page)
        page.navigate("/")

    rows = course_rows([CourseCard(name, cid, key=cid) for cid, name in courses], 5)

    sidebar = Sidebar(
        controls=[
            ft.Container(expand= 3), 
            stx.Button(
                label_text = "Cerrar sesión",
                variant = "tonal", 
                icon=ft.Icons.EXIT_TO_APP, 
                on_click=logout
            )
        ]
    )
    content = ft.Container(
        content=stx.Card(content=[*rows], heading="Tus clases", level=1),
        expand=True,
        padding=32,
    )
    return page_view(
        controls=[
            ft.Row(
                controls=[sidebar, content], 
                expand=True, 
                vertical_alignment=ft.CrossAxisAlignment.START)
            ],
        appbar=top_bar(f"{teacher.name} · id de profesor: {teacher.id}"),
    )
