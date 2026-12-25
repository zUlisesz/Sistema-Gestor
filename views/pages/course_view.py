"""Vista de un curso (ruta "/course/:course_id"); cambia segun el rol del usuario."""

import flet as ft
from standard import Standard as stx

from .. import session
from ..components import CourseHeader, NoticesList, data_table, form_dialog, page_view

NO_TEACHER = "Docente no asignado"
BACK_ROUTES = {"admin": "/admin", "student": "/student", "teacher": "/teacher"}


@ft.component
def CourseView():
    page = ft.context.page
    course_id = ft.use_route_params().get("course_id", "")
    user = session.get_user(page)
    services = session.get_services(page)
    role = session.role_of(user)
    is_admin, is_student = role == "admin", role == "student"
    back_route = BACK_ROUTES.get(role, "/")

    refresh, set_refresh = ft.use_state(0)
    notice_open, set_notice_open = ft.use_state(False)
    notice_title, set_notice_title = ft.use_state("")
    notice_body, set_notice_body = ft.use_state("")
    selected_teacher, set_selected_teacher = ft.use_state(None)
    assigned_msg, set_assigned_msg = ft.use_state(None)

    course = ft.use_memo(lambda: services.course.get(course_id), [course_id])
    teacher_name = ft.use_memo(lambda: services.course.teacher_name(course_id), [course_id, refresh])
    teachers = ft.use_memo(lambda: services.admin.teachers() if is_admin else [], [is_admin])
    students = ft.use_memo(lambda: services.course.students(course_id), [course_id, refresh])
    notices = ft.use_memo(lambda: services.course.notices(course_id), [course_id, refresh])

    def close_notice(e=None):
        set_notice_open(False)
        set_notice_title("")
        set_notice_body("")

    def publish(e):
        if services.teacher.publish_notice(notice_title, notice_body, course_id):
            close_notice()
            set_refresh(refresh + 1)

    def assign(e):
        if not selected_teacher:
            return
        services.admin.assign_teacher(selected_teacher, course_id)
        set_assigned_msg(f"Docente: {services.course.teacher_name(course_id)} asignado al curso: {course.name}")
        set_selected_teacher(None)
        set_refresh(refresh + 1)

    def action(e):
        if is_admin:
            services.admin.delete_course(course_id)
        elif is_student:
            services.student.leave_course(user.id, course_id)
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

    header = CourseHeader(
        course,
        teacher_name or NO_TEACHER,
        on_back=lambda e: page.navigate(back_route),
        on_notice=(lambda e: set_notice_open(True)) if role == "teacher" else None,
    )
    students_card = stx.Card(
        ft.Column([data_table(["ID", "Nombre", "Correo", "Carrera"], students)], scroll=ft.ScrollMode.AUTO, height=360),
        heading="Estudiantes inscritos",
        level=1,
        col={"xs": 12, "md": 8},
    )
    notices_card = stx.Card(NoticesList(notices), heading="Avisos de la clase", level=1, col={"xs": 12, "md": 4})

    blocks = [header, ft.ResponsiveRow([students_card, notices_card], spacing=24, run_spacing=24)]
    if is_admin and teacher_name is None:
        options = [stx.Option(str(tid), f"{tid} - {tname}") for tid, tname in teachers]
        blocks.append(
            stx.Card(
                [
                    stx.Select("Profesores disponibles", options, selected_teacher, set_selected_teacher),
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
    return page_view([ft.Container(ft.Column(blocks, spacing=24), padding=20)], padding=0)
