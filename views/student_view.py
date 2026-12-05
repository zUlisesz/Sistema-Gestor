"""Vista del estudiante (ruta "/student")."""

import flet as ft

from controllers.student_controller import StudentController

from .components import CourseCard, course_rows, top_bar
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
            set_enroll_status(("El id del curso debe ser numerico", ft.Colors.RED_200))
            return
        if std.enter_to_course(student.id, course_id):
            set_course_id_text("")
            set_enroll_status(("Inscripción al curso completada correctamente", ft.Colors.GREEN_200))
            set_refresh(refresh + 1)
        else:
            set_enroll_status(("Id de curso inexistente o ya estás inscrito a este curso", ft.Colors.RED_200))

    if available_open:
        if not available:
            text = "No hay cursos disponibles en este momento."
        else:
            text = "\n\n" + "\n".join(
                f"ID del curso: {row[0]} - Nombre del curso: {row[1]}" for row in available
            )
        dialog = ft.AlertDialog(
            title=ft.Text("Cursos Disponibles"),
            content=ft.Text(text),
            actions_alignment=ft.MainAxisAlignment.END,
            on_dismiss=lambda e: set_available_open(False),
        )
    elif enroll_open:
        dialog = ft.BottomSheet(
            content=ft.Container(
                width=500,
                height=200,
                alignment=ft.Alignment.CENTER,
                padding=30,
                content=ft.Column(
                    spacing=20,
                    controls=[
                        ft.TextField(label="Id del curso", width=300, value=course_id_text,
                                     on_change=lambda e: set_course_id_text(e.control.value)),
                        ft.Text(enroll_status[0] if enroll_status else "",
                                color=enroll_status[1] if enroll_status else None,
                                visible=enroll_status is not None),
                        ft.Button("Inscribirme al curso", width=300, on_click=enroll),
                    ],
                ),
            ),
            dismissible=True,
            on_dismiss=close_enroll,
            elevation=10,
        )
    else:
        dialog = None
    ft.use_dialog(dialog)

    def logout(e):
        session.logout(page)
        page.navigate("/")

    rows = course_rows([CourseCard(name, cid) for cid, name in my_courses], 5)
    btn = ft.ButtonStyle(bgcolor="#1e40af", color="white")

    sidebar = ft.Container(
        width=200,
        bgcolor="#1e40af",
        padding=20,
        content=ft.Column(
            controls=[
                ft.Button("Ver cursos disponibles", icon=ft.Icons.GRADING, style=btn,
                          on_click=lambda e: set_available_open(True)),
                ft.Button("Inscribirme a un curso", icon=ft.Icons.SCHOOL, style=btn,
                          on_click=lambda e: set_enroll_open(True)),
                ft.Button("Cerrar sesión", icon=ft.Icons.EXIT_TO_APP, style=btn, on_click=logout),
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
                    controls=[ft.Text("Tus cursos", size=20, color="#1f2937", weight=ft.FontWeight.BOLD), *rows],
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
                controls=[top_bar(f"{student.name} \t\t id de estudiante: {student.id}"), content_layout],
                expand=True,
            )
        ],
        vertical_alignment=ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.START,
        bgcolor="#f3f4f6",
    )
