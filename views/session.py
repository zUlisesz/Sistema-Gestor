"""Estado por pagina (`page.data`): usuario en sesion y servicios del factory.

Por pagina y no global, para que cada cliente web tenga los suyos.
"""

from models.administrador import Admin
from models.student import Student
from models.teacher import Teacher


def init(page, services):
    page.data = {"my_user": None, "services": services}


def get_services(page):
    return page.data["services"]


def get_user(page):
    return (page.data or {}).get("my_user")


def login(page, user):
    page.data["my_user"] = user


def logout(page):
    page.data["my_user"] = None


def role_of(user):
    if isinstance(user, Admin):
        return "admin"
    if isinstance(user, Student):
        return "student"
    if isinstance(user, Teacher):
        return "teacher"
    return None
