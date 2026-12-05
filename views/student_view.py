"""Vista del estudiante (ruta "/student")."""

import flet as ft
import Standard as stx

from controllers.student_controller import StudentController

from .components import CourseCard, Sidebar, course_rows, form_dialog, page_view, top_bar
from . import session


@ft.component
def StudentView():
    student = session.get_user(ft.context.page)
    std = ft.use_memo(StudentController, [])
    page = ft.context.page
    refresh, set_refresh = ft.use_state(0)
    available_open, set_available_open = ft.use_state(False)
    enroll_open, set_enroll_open = ft.use_state(False)
    course_id_text, set_course_id_text = ft.use_state("")
    enroll_status, set_enroll_status = ft.use_state(None)  # (texto, color) | None

    def load_courses():
        names = std.get_courses_name(student.id) or []
        ids = std.get_courses_id(student.id) or []
        return list(zip(ids, names))

    my_courses = ft.use_memo(load_courses, [refresh])
    available = ft.use_memo(lambda: std.get_available_courses(), [available_open])

    def close_enroll(e=None):
        set_enroll_open(False)
        set_course_id_text("")
        set_enroll_status(None)

    def enroll(e):
        try:
            course_id = int(course_id_text.strip())
        except ValueError:
            set_enroll_status(("El id del curso debe ser numérico", stx.ERROR))
            return
        if std.enter_to_course(student.id, course_id):
            set_course_id_text("")
            set_enroll_status(("Inscripción al curso completada correctamente", stx.OK))
            set_refresh(refresh + 1)
        else:
            set_enroll_status(("Id de curso inexistente o ya estás inscrito a este curso", stx.ERROR))

    if available_open:
        if not available:
            text = "No hay cursos disponibles en este momento."
        else:
            text = "\n".join(f"ID {row[0]} · {row[1]}" for row in available)
        dialog = stx.Modal(
            "Cursos disponibles",
            text,
            actions=[stx.Button("Cerrar", "ghost", on_click=lambda e: set_available_open(False))],
            icon=ft.Icons.GRADING,
            kind="accent",
            on_dismiss=lambda e: set_available_open(False),
        )
    elif enroll_open:
        dialog = form_dialog(
            "Inscribirme a un curso",
            [
                stx.Input("Id del curso", course_id_text, on_change=set_course_id_text),
                stx.Text(enroll_status[0] if enroll_status else "", 14,
                         enroll_status[1] if enroll_status else stx.INK,
                         visible=enroll_status is not None),
            ],
            actions=[
                stx.Button("Cancelar", "ghost", on_click=close_enroll),
                stx.Button("Inscribirme al curso", on_click=enroll),
            ],
            on_dismiss=close_enroll,
        )
    else:
        dialog = None
    ft.use_dialog(dialog)

    def logout(e):
        session.logout(page)
        page.navigate("/")

    rows = course_rows([CourseCard(name, cid, key=cid) for cid, name in my_courses], 5)

    sidebar = Sidebar(
        [
            stx.Button("Ver cursos disponibles", "tonal", icon=ft.Icons.GRADING,
                       on_click=lambda e: set_available_open(True)),
            stx.Button("Inscribirme a un curso", "tonal", icon=ft.Icons.SCHOOL,
                       on_click=lambda e: set_enroll_open(True)),
            stx.Button("Cerrar sesión", "ghost", icon=ft.Icons.EXIT_TO_APP, on_click=logout),
        ]
    )
    content = ft.Container(stx.Card([*rows], heading="Tus cursos", level=1), expand=True, padding=32)
    return page_view(
        [ft.Row([sidebar, content], expand=True, vertical_alignment=ft.CrossAxisAlignment.START)],
        appbar=top_bar(f"{student.name} · id de estudiante: {student.id}"),
    )
