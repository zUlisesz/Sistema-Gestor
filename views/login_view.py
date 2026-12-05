"""Vista de login (ruta "/")."""

import flet as ft

from controllers.login_controller import LoginController
from services.database import DatabaseError

from . import session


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
    status, set_status = ft.use_state(("", ft.Colors.RED_400))
    controller = ft.use_memo(LoginController, [])
    page = ft.context.page

    def login_clicked(e):
        mail, pwd = email.strip(), password.strip()
        if not mail or not pwd:
            set_status(("Por favor, llena todos los campos.", ft.Colors.RED_400))
            return
        try:
            success, message, rol = controller.login(mail, pwd)
        except (DatabaseError, RuntimeError) as error:
            set_status((str(error), ft.Colors.RED))
            return
        if not success:
            set_status((message, ft.Colors.RED))
            return
        user = _load_user(rol, mail)
        if user is None:
            set_status(("No se pudo cargar el perfil del usuario.", ft.Colors.RED))
            return
        session.login(page, user)
        set_password("")
        set_status((message, ft.Colors.GREEN))
        page.navigate(f"/{rol}")

    return ft.View(
        route=ft.use_view_path(),
        controls=[
            ft.Column(
                spacing=20,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text("Inicio de sesión", size=24, weight=ft.FontWeight.BOLD),
                    ft.TextField(label="Correo electrónico", width=300, value=email,
                                 on_change=lambda e: set_email(e.control.value)),
                    ft.TextField(label="Contraseña", password=True, can_reveal_password=True,
                                 width=300, value=password,
                                 on_change=lambda e: set_password(e.control.value)),
                    ft.TextButton("Crear cuenta", on_click=lambda _: page.navigate("/signup")),
                    ft.Button("Iniciar sesión", on_click=login_clicked),
                    ft.Text(status[0], color=status[1]),
                ],
            )
        ],
        vertical_alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )
