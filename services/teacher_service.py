"""Casos de uso del profesor: sus clases y los avisos."""


class TeacherService:
    def __init__(self, course_repository):
        self.courses = course_repository

    def my_courses(self, teacher_id):
        """Filas `(id, nombre)` de las clases del profesor."""
        return self.courses.get_courses_of(teacher_id)

    def publish_notice(self, title, content, course_id):
        """Publica un aviso si titulo y contenido no estan vacios. Devuelve True si se publico."""
        title, content = title.strip(), content.strip()
        if not title or not content:
            return False
        self.courses.insert_post(title, content, course_id)
        return True
