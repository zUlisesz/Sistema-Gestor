"""Shell declarativo de la Flet app: tema, rutas y guard de sesion/rol."""

import flet as ft
from standard import Standard as stx

from . import session
from .components import page_view
from .pages.admin_view import AdminView
from .pages.course_view import CourseView
from .pages.login_view import LoginView
from .pages.signup_view import SignupView
from .pages.student_view import StudentView
from .pages.teacher_view import TeacherView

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
        return page_view([])
    return child()

@ft.component
def NotFound():
    return page_view([stx.Display("404 - Página no encontrada", 24)], center=True)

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

def main(page: ft.Page, services):
    """Monta la app; `services` llega ya armado desde `factory.build_services()`."""
    stx.setup_page(page, "Sistema Gestor")  # tema claro/oscuro, fuentes y fondo del Estándar UI
    session.init(page, services)
    page.render_views(App)
