"""Vista de registro (ruta "/signup")."""

import flet as ft
import Standard as stx

from controllers.login_controller import LoginController

from .components import page_view

CAREERS = ["Ciencias de la computación", "Ciencia de datos", "Tecnologías de la información"]
ROLES = [("student", "Estudiante"), ("teacher", "Profesor"), ("admin", "Administrador")]


@ft.component
def SignupView():
    name, set_name = ft.use_state("")
    email, set_email = ft.use_state("")
    password, set_password = ft.use_state("")
    rol, set_rol = ft.use_state(None)
    career, set_career = ft.use_state(None)
    form_key, set_form_key = ft.use_state(0)  # cambia al registrar: los campos stx parten de cero
    status, set_status = ft.use_state(("", stx.ERROR))
    controller = ft.use_memo(LoginController, [])
    page = ft.context.page

    def on_submit(e):
        success, message = controller.sign_up(name, email, password, rol, career)
        set_status((message, stx.OK if success else stx.ERROR))
        if success:
            set_name("")
            set_email("")
            set_password("")
            set_rol(None)
            set_career(None)
            set_form_key(form_key + 1)

    fields = [
        stx.Input("Nombre", name, on_change=set_name, key=f"name{form_key}"),
        stx.Input("Correo electrónico", email, on_change=set_email, key=f"email{form_key}"),
        stx.Input("Contraseña", password, password=True, on_change=set_password, key=f"pwd{form_key}"),
        stx.Select("Rol", [stx.Option(k, label) for k, label in ROLES], rol, set_rol, key=f"rol{form_key}"),
    ]
    if rol == "student":
        fields.append(stx.Select("Carrera", CAREERS, career, set_career, key=f"career{form_key}"))
    card = stx.Card(
        [
            *fields,
            stx.Text(status[0], 14, status[1], visible=bool(status[0])),
            stx.Button("Registrarse", on_click=on_submit),
            stx.Button("Volver al login", "ghost", on_click=lambda e: page.navigate("/")),
        ],
        heading="Formulario de registro",
    )
    return page_view([ft.Container(card, width=380, padding=24), ft.Container(stx.DarkModeSwitch(), width=380, padding=ft.Padding.symmetric(horizontal=24))], center=True)
