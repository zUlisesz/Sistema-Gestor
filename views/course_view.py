"""Vista de un curso (ruta "/course/:course_id"); cambia segun el rol del usuario."""

import flet as ft

from controllers.admin_controller import AdminController
from controllers.course_controller import CourseController
from controllers.student_controller import StudentController
from controllers.teacher_controller import TeacherController
from models.administrador import Admin
from models.student import Student

from .components import data_table, rounded_style
from . import session


def _notice_card(name, content, date):
    return ft.Container(
        width=340,
        height=120,
        bgcolor="#e0e7ff",
        border_radius=10,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            controls=[
                ft.Text(f"{name} | fecha: {date}", size=16, weight=ft.FontWeight.BOLD),
                ft.Text(content, size=12, weight=ft.FontWeight.W_300),
            ]
        ),
        padding=10,
        margin=5,
    )


def _panel(content):
    return ft.Container(
        expand=True,
        content=content,
        margin=ft.Margin.only(top=10),
        padding=10,
        bgcolor="#f9fafb",
        border_radius=8,
        border=ft.Border.all(1, "#e5e7eb"),
    )


@ft.component
def CourseView():
    course_id = ft.use_route_params().get("course_id", "")
    instance = session.get_user(ft.context.page)
    page = ft.context.page
    cc = ft.use_memo(CourseController, [])
    adm = ft.use_memo(AdminController, [])
    std = ft.use_memo(StudentController, [])
    tc = ft.use_memo(TeacherController, [])

    refresh, set_refresh = ft.use_state(0)
    notice_open, set_notice_open = ft.use_state(False)
    notice_title, set_notice_title = ft.use_state("")
    notice_body, set_notice_body = ft.use_state("")
    selected_teacher, set_selected_teacher = ft.use_state(None)
    assigned_msg, set_assigned_msg = ft.use_state(None)

    course = ft.use_memo(lambda: cc.create_course(course_id), [course_id])
    docente_name = ft.use_memo(lambda: adm.get_courses_teacher(course_id), [course_id, refresh])
    teachers = ft.use_memo(lambda: adm.check_teachers(), [])
    students = ft.use_memo(lambda: cc.get_students_of(course_id) or [], [course_id, refresh])
    notices = ft.use_memo(lambda: cc.get_post(course_id) or [], [course_id, refresh])

    is_admin = isinstance(instance, Admin)
    is_student = isinstance(instance, Student)
    back_route = "/admin" if is_admin else "/student" if is_student else "/teacher"

    def close_notice(e=None):
        set_notice_open(False)
        set_notice_title("")
        set_notice_body("")

    def publish(e):
        title, body = notice_title.strip(), notice_body.strip()
        if not title or not body:
            return
        tc.make_post(title, body, course_id)
        close_notice()
        set_refresh(refresh + 1)

    def assign(e):
        if not selected_teacher:
            return
        teacher_id = int(selected_teacher.partition(" - ")[0])
        adm.assign_teacher(teacher_id=teacher_id, course_id=course_id)
        set_assigned_msg(f"Docente: {adm.get_courses_teacher(course_id)} asignado al curso: {course.name}")
        set_selected_teacher(None)
        set_refresh(refresh + 1)

    def action(e):
        if is_admin:
            cc.delete_course(course_id)
        elif is_student:
            std.leave_course(instance.id, course_id)
        page.navigate(back_route)

    if assigned_msg:
        dialog = ft.AlertDialog(content=ft.Text(assigned_msg), on_dismiss=lambda e: set_assigned_msg(None))
    elif notice_open:
        dialog = ft.BottomSheet(
            content=ft.Container(
                width=400,
                height=300,
                alignment=ft.Alignment.CENTER,
                padding=30,
                content=ft.Column(
                    spacing=20,
                    controls=[
                        ft.TextField(label="Título del aviso", width=400, value=notice_title,
                                     on_change=lambda e: set_notice_title(e.control.value)),
                        ft.TextField(label="Contenido del aviso", width=400, value=notice_body,
                                     on_change=lambda e: set_notice_body(e.control.value)),
                        ft.Button("Publicar aviso", elevation=10, width=400, on_click=publish,
                                  style=rounded_style()),
                    ],
                ),
            ),
            dismissible=True,
            on_dismiss=close_notice,
            elevation=10,
        )
    else:
        dialog = None
    ft.use_dialog(dialog)

    if course is None:
        return ft.View(
            route=ft.use_view_path(),
            controls=[ft.Text("Curso no encontrado", size=24)],
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )

    unassigned = "Docente no asignado" in f"Docente: {docente_name}"

    header = ft.Card(
        content=ft.Container(
            padding=20,
            expand=True,
            bgcolor="#2563eb",
            border_radius=10,
            content=ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text(f"Curso: {course.name}", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                            ft.Text(f"Descripción: {course.description}", size=16, color=ft.Colors.WHITE),
                            ft.Text(f"Docente: {docente_name}", size=16, color=ft.Colors.WHITE),
                        ],
                        spacing=10,
                    ),
                    ft.Column(
                        controls=[
                            ft.Button("Volver", icon=ft.Icons.EXIT_TO_APP, style=rounded_style(),
                                      on_click=lambda e: page.navigate(back_route)),
                            ft.Button("Enviar aviso", icon=ft.Icons.MESSAGE, style=rounded_style(),
                                      on_click=lambda e: set_notice_open(True),
                                      visible=not is_admin and not is_student),
                        ],
                        spacing=10,
                    ),
                ],
                spacing=100,
            ),
        )
    )

    content_layout = ft.Container(
        expand=True,
        bgcolor="#ffffff",
        border_radius=ft.BorderRadius.only(top_left=20),
        padding=20,
        content=ft.Row(
            controls=[
                ft.Container(
                    expand=2,
                    content=ft.Column(
                        controls=[
                            ft.Text("Estudiantes inscritos", size=20, color="#1f2937", weight=ft.FontWeight.BOLD),
                            _panel(ft.Column(
                                controls=[data_table(["ID", "Nombre", "Correo", "Carrera"], students, heading_height=40)],
                                scroll=ft.ScrollMode.AUTO,
                            )),
                        ],
                        spacing=25,
                    ),
                ),
                ft.Container(
                    expand=1,
                    content=ft.Column(
                        controls=[
                            ft.Text("Avisos de la clase", size=20, color="#1f2937", weight=ft.FontWeight.BOLD),
                            _panel(ft.Column(
                                controls=[_notice_card(n[0], n[2], n[1]) for n in notices],
                                width=400,
                                scroll=ft.ScrollMode.AUTO,
                            )),
                        ]
                    ),
                ),
            ],
            spacing=40,
        ),
    )

    admin_controls = ft.Card(
        elevation=2,
        content=ft.Container(
            padding=10,
            content=ft.Column(
                controls=[
                    ft.Dropdown(label="Profesores disponibles", width=320, value=selected_teacher,
                                options=[ft.dropdown.Option(t) for t in teachers],
                                visible=unassigned,
                                on_select=lambda e: set_selected_teacher(e.control.value)),
                    ft.Button("Asignar profesor", elevation=10, on_click=assign, visible=unassigned,
                              style=rounded_style()),
                ],
                spacing=10,
            ),
        ),
        visible=is_admin and unassigned,
    )

    action_controls = ft.Row(
        controls=[
            ft.Button(
                "Eliminar curso" if is_admin else "Abandonar el curso",
                on_click=action,
                elevation=10,
                style=rounded_style("#dc2626"),
                visible=is_admin or is_student,
            )
        ],
        spacing=10,
    )

    return ft.View(
        route=ft.use_view_path(),
        controls=[header, content_layout, admin_controls, action_controls],
        vertical_alignment=ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.START,
        bgcolor="#f3f4f6",
    )
