"""Vista de login (ruta "/")."""

import flet as ft
import Standard as stx

from controllers.login_controller import LoginController
from services.database import DatabaseError

from . import session
from .components import page_view


def _load_user(rol, email):
    if rol == "student":
        from controllers.student_controller import StudentController
        return StudentController().create_student(email)
    if rol == "teacher":
        from controllers.teacher_controller import TeacherController
        return TeacherController().create_teacher(email)
    if rol == "admin":
        from controllers.admin_controller import AdminController
        return AdminController().create_admin(email)
    return None


@ft.component
def LoginView():
    email, set_email = ft.use_state("")
    password, set_password = ft.use_state("")
    status, set_status = ft.use_state(("", stx.ERROR))
    controller = ft.use_memo(LoginController, [])
    page = ft.context.page

    def login_clicked(e):
        mail, pwd = email.strip(), password.strip()
        if not mail or not pwd:
            set_status(("Por favor, llena todos los campos.", stx.ERROR))
            return
        try:
            success, message, rol = controller.login(mail, pwd)
        except (DatabaseError, RuntimeError) as error:
            set_status((str(error), stx.ERROR))
            return
        if not success:
            set_status((message, stx.ERROR))
            return
        user = _load_user(rol, mail)
        if user is None:
            set_status(("No se pudo cargar el perfil del usuario.", stx.ERROR))
            return
        session.login(page, user)
        set_password("")
        set_status((message, stx.OK))
        page.navigate(f"/{rol}")

    card = stx.Card(
        [
            stx.Input("Correo electrónico", email, on_change=set_email),
            stx.Input("Contraseña", password, password=True, on_change=set_password),
            stx.Text(status[0], 14, status[1], visible=bool(status[0])),
            stx.Button("Iniciar sesión", on_click=login_clicked),
            stx.Button("Crear cuenta", "ghost", on_click=lambda _: page.navigate("/signup")),
        ],
        heading="Inicio de sesión",
    )
    return page_view(
        [ft.Container(card, width=380, padding=24), ft.Container(stx.DarkModeSwitch(), width=380, padding=ft.Padding.symmetric(horizontal=24))],
        center=True,
    )
