"""Lista de avisos de un curso."""

import flet as ft
from standard import Standard as stx


def NoticesList(notices, height=360):
    """`notices`: filas `(titulo, fecha, contenido)`."""
    return ft.Column(
        [
            stx.ListItem(n[0], f"{n[2]}  ·  {n[1]}", initial=str(n[0])[:1].upper(), index=i, key=i)
            for i, n in enumerate(notices)
        ] or [stx.Text("Aún no hay avisos.", 14, stx.MUTED)],
        scroll=ft.ScrollMode.AUTO,
        height=height,
    )
