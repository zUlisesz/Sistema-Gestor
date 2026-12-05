"""Sesion de la app, guardada por pagina (`page.data`) para que cada cliente web tenga la suya."""

from models.administrador import Admin
from models.student import Student


def get_user(page):
    return (page.data or {}).get("my_user")


def login(page, user):
    page.data = {"my_user": user}


def logout(page):
    page.data = {"my_user": None}


def role_of(user):
    if isinstance(user, Admin):
        return "admin"
    if isinstance(user, Student):
        return "student"
    return "teacher" if user is not None else None
