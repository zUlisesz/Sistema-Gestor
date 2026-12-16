"""Raiz de composicion: arma base de datos -> repositorios -> servicios.

Es el unico modulo que conoce todas las capas; las vistas reciben ya armado el
contenedor `Services` y nunca construyen repositorios ni conexiones.
"""

from dataclasses import dataclass

from database.connection import connect_db
from database.seed import seed_demo
from repositories.course_repository import CourseRepository
from repositories.student_course_repository import StudentCourseRepository
from repositories.student_repository import StudentRepository
from repositories.user_repository import UserRepository
from services.admin_service import AdminService
from services.auth_service import AuthService
from services.course_service import CourseService
from services.student_service import StudentService
from services.teacher_service import TeacherService


@dataclass(frozen=True)
class Services:
    auth: AuthService
    admin: AdminService
    course: CourseService
    student: StudentService
    teacher: TeacherService
    _connection: object = None

    def close(self):
        """Cierra la conexion si la abrio el factory."""
        if self._connection is not None:
            self._connection.close()


def init_database():
    """Aplica el schema y siembra los datos demo si la BD esta vacia."""
    conn = connect_db()
    try:
        return seed_demo(conn)
    finally:
        conn.close()


def build_services(connection=None):
    """Crea los servicios sobre una conexion compartida.

    Sin `connection` abre una (y `Services.close()` la cierra); con una dada
    (p. ej. SQLite en memoria en tests) la usa y no la cierra.
    """
    owns = connection is None
    conn = connect_db() if owns else connection

    users = UserRepository(conn)
    students = StudentRepository(conn)
    courses = CourseRepository(conn)
    enrollments = StudentCourseRepository(conn)

    return Services(
        auth=AuthService(users, students),
        admin=AdminService(courses, users),
        course=CourseService(courses),
        student=StudentService(enrollments),
        teacher=TeacherService(courses),
        _connection=conn if owns else None,
    )
