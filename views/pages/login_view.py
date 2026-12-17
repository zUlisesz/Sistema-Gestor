"""Vista de login (ruta "/")."""

import flet as ft
from standard import Standard as stx

from .. import session
from ..components import page_view


@ft.component
def LoginView():
    page = ft.context.page
    auth = session.get_services(page).auth
    email, set_email = ft.use_state("")
    password, set_password = ft.use_state("")
    status, set_status = ft.use_state(("", stx.ERROR))

    def login_clicked(e):
        try:
            success, message, rol, user = auth.login(email, password)
        except RuntimeError as error:  # BD o dependencia no disponible
            set_status((str(error), stx.ERROR))
            return
        if not success:
            set_status((message, stx.ERROR))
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
