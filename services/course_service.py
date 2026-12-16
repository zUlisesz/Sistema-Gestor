"""Consultas de un curso compartidas por todos los roles."""


class CourseService:
    def __init__(self, course_repository):
        self.courses = course_repository

    def get(self, course_id):
        return self.courses.get_course(course_id)

    def summaries(self):
        """Filas `(id, nombre)` de todos los cursos."""
        return self.courses.get_summaries()

    def teacher_name(self, course_id):
        """Nombre del docente asignado, o None si no hay."""
        return self.courses.get_teacher_of_the_course(course_id)

    def students(self, course_id):
        return self.courses.get_belongers_to(course_id) or []

    def notices(self, course_id):
        return self.courses.get_notices(course_id) or []
