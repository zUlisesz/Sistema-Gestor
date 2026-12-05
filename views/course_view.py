"""Vista de un curso (ruta "/course/:course_id"); cambia segun el rol del usuario."""

import flet as ft
import Standard as stx

from controllers.admin_controller import AdminController
from controllers.course_controller import CourseController
from controllers.student_controller import StudentController
from controllers.teacher_controller import TeacherController
from models.administrador import Admin
from models.student import Student

from .components import data_table, form_dialog, page_view
from . import session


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
        dialog = stx.Modal(
            "Docente asignado",
            assigned_msg,
            actions=[stx.Button("Aceptar", on_click=lambda e: set_assigned_msg(None))],
            icon=ft.Icons.CHECK_ROUNDED,
            kind="ok",
            on_dismiss=lambda e: set_assigned_msg(None),
        )
    elif notice_open:
        dialog = form_dialog(
            "Enviar aviso",
            [
                stx.Input("Título del aviso", notice_title, on_change=set_notice_title),
                stx.Input("Contenido del aviso", notice_body, on_change=set_notice_body),
            ],
            actions=[
                stx.Button("Cancelar", "ghost", on_click=close_notice),
                stx.Button("Publicar aviso", on_click=publish),
            ],
            on_dismiss=close_notice,
        )
    else:
        dialog = None
    ft.use_dialog(dialog)

    if course is None:
        return page_view([stx.Display("Curso no encontrado", 24)], center=True)

    unassigned = "Docente no asignado" in f"Docente: {docente_name}"

    header = stx.Surface(
        ft.Row(
            [
                ft.Column(
                    [
                        stx.Display(f"Curso: {course.name}", 24, stx.ON_HERO),
                        stx.Text(f"Descripción: {course.description}", 16, stx.ON_HERO),
                        stx.Text(f"Docente: {docente_name}", 16, stx.ON_HERO),
                    ],
                    spacing=8,
                    expand=True,
                ),
                ft.Column(
                    [
                        stx.Button("Volver", "secondary", icon=ft.Icons.ARROW_BACK,
                                   on_click=lambda e: page.navigate(back_route)),
                        stx.Button("Enviar aviso", "elevated", icon=ft.Icons.MESSAGE,
                                   on_click=lambda e: set_notice_open(True)) if not is_admin and not is_student else ft.Container(),
                    ],
                    spacing=10,
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
        bgcolor=stx.HERO,
    )

    students_card = stx.Card(
        ft.Column([data_table(["ID", "Nombre", "Correo", "Carrera"], students)], scroll=ft.ScrollMode.AUTO, height=360),
        heading="Estudiantes inscritos",
        level=1,
        col={"xs": 12, "md": 8},
    )
    notices_card = stx.Card(
        ft.Column(
            [
                stx.ListItem(n[0], f"{n[2]}  ·  {n[1]}", initial=str(n[0])[:1].upper(), index=i, key=i)
                for i, n in enumerate(notices)
            ] or [stx.Text("Aún no hay avisos.", 14, stx.MUTED)],
            scroll=ft.ScrollMode.AUTO,
            height=360,
        ),
        heading="Avisos de la clase",
        level=1,
        col={"xs": 12, "md": 4},
    )

    blocks = [header, ft.ResponsiveRow([students_card, notices_card], spacing=24, run_spacing=24)]
    if is_admin and unassigned:
        blocks.append(
            stx.Card(
                [
                    stx.Select("Profesores disponibles", list(teachers), selected_teacher, set_selected_teacher),
                    stx.Button("Asignar profesor", on_click=assign),
                ],
                heading="Asignar profesor",
                level=1,
            )
        )
    if is_admin or is_student:
        blocks.append(
            ft.Row(
                [
                    stx.Button(
                        "Eliminar curso" if is_admin else "Abandonar el curso",
                        "danger" if is_admin else "secondary",
                        on_click=action,
                    )
                ]
            )
        )
    return page_view([ft.Container(ft.Column(blocks, spacing=24), padding=32)])
