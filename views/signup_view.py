"""Vista de registro (ruta "/signup")."""

import flet as ft

from controllers.login_controller import LoginController

CAREERS = ["Ciencias de la computación", "Ciencia de datos", "Tecnologías de la información"]
ROLES = ["student", "teacher", "admin"]


@ft.component
def SignupView():
    name, set_name = ft.use_state("")
    email, set_email = ft.use_state("")
    password, set_password = ft.use_state("")
    rol, set_rol = ft.use_state(None)
    career, set_career = ft.use_state(None)
    status, set_status = ft.use_state(("", ft.Colors.RED_400))
    controller = ft.use_memo(LoginController, [])
    page = ft.context.page

    def on_submit(e):
        success, message = controller.sign_up(name, email, password, rol, career)
        set_status((message, ft.Colors.GREEN if success else ft.Colors.RED))
        if success:
            set_name("")
            set_email("")
            set_password("")
            set_rol(None)
            set_career(None)

    return ft.View(
        route=ft.use_view_path(),
        controls=[
            ft.Column(
                controls=[
                    ft.Text("Formulario de registro", size=24, weight="bold"),
                    ft.TextField(label="Nombre", width=300, value=name,
                                 on_change=lambda e: set_name(e.control.value)),
                    ft.TextField(label="Correo electrónico", width=300, value=email,
                                 on_change=lambda e: set_email(e.control.value)),
                    ft.TextField(label="Contraseña", password=True, can_reveal_password=True,
                                 width=300, value=password,
                                 on_change=lambda e: set_password(e.control.value)),
                    ft.Dropdown(label="Rol", width=300, value=rol,
                                options=[ft.dropdown.Option(r) for r in ROLES],
                                on_select=lambda e: set_rol(e.control.value)),
                    ft.Dropdown(label="Carrera", width=300, value=career,
                                visible=rol == "student",
                                options=[ft.dropdown.Option(c) for c in CAREERS],
                                on_select=lambda e: set_career(e.control.value)),
                    ft.Row(
                        [ft.Button("Registrarse", on_click=on_submit),
                         ft.TextButton("Volver al login", on_click=lambda e: page.navigate("/"))],
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    ft.Text(status[0], color=status[1]),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            )
        ],
        vertical_alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )
