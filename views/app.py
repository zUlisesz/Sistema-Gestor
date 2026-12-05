"""Shell declarativo de la Flet app: tema, rutas y guard de sesion/rol."""

import flet as ft

from . import session
from .admin_view import AdminView
from .course_view import CourseView
from .login_view import LoginView
from .signup_view import SignupView
from .student_view import StudentView
from .teacher_view import TeacherView

ALL_ROLES = ("admin", "teacher", "student")


@ft.component
def Protected(child, roles):
    """Renderiza `child` solo si hay sesion y su rol esta en `roles`; si no, vuelve al login."""
    page = ft.context.page
    user = session.get_user(page)
    allowed = session.role_of(user) in roles

    def redirect():
        if not allowed:
            page.navigate("/")

    ft.use_effect(redirect, [allowed])
    if not allowed:
        return ft.View(route=ft.use_view_path(), controls=[])
    return child()


@ft.component
def NotFound():
    return ft.View(
        route=ft.use_view_path(),
        controls=[ft.Text("404 - Pagina no encontrada", size=24)],
        vertical_alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )


def _protected(view, roles):
    @ft.component
    def Guarded():
        return Protected(view, roles)

    return Guarded


@ft.component
def App():
    return ft.Router(
        [
            ft.Route(index=True, component=LoginView),
            ft.Route(path="signup", component=SignupView),
            ft.Route(path="student", component=_protected(StudentView, ("student",))),
            ft.Route(path="teacher", component=_protected(TeacherView, ("teacher",))),
            ft.Route(path="admin", component=_protected(AdminView, ("admin",))),
            ft.Route(path="course/:course_id", component=_protected(CourseView, ALL_ROLES)),
        ],
        not_found=NotFound,
        manage_views=True,
    )


def main(page: ft.Page):
    page.title = "Sistema Gestor"
    page.scroll = ft.ScrollMode.AUTO
    page.theme_mode = ft.ThemeMode.LIGHT  # los colores de las vistas asumen fondo claro
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.BLUE)
    page.data = {"my_user": None}
    page.render_views(App)
