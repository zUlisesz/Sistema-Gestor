"""Persistencia de inscripciones de estudiantes en cursos."""

from .base import BaseRepository


class StudentCourseRepository(BaseRepository):
    def register_student(self, student_id, course_id):
        query = "INSERT INTO students_courses(student_id, course_id) VALUES (?, ?)"
        return self.execute(query, (student_id, course_id))

    def look_for_student(self, id_student):
        return bool(self.get_one("SELECT id FROM users WHERE id = ? AND rol = ?", (id_student, "student")))

    def look_for_course(self, id_course):
        return bool(self.get_one("SELECT id FROM courses WHERE id = ?", (id_course,)))

    def course_name(self, id):
        row = self.get_one("SELECT name FROM courses WHERE id = ?", (id,))
        return row[0] if row else None

    def get_my_courses(self, id):
        query = """
            SELECT c.name
            FROM students_courses sc
            JOIN courses c ON sc.course_id = c.id
            WHERE sc.student_id = ?
        """
        return [row[0] for row in self.get_all(query, (id,))]

    def get_courses_of(self, student_id):
        """Filas `(id, nombre)` de los cursos en los que esta inscrito el estudiante."""
        query = """
            SELECT c.id, c.name
            FROM students_courses sc
            JOIN courses c ON sc.course_id = c.id
            WHERE sc.student_id = ?
        """
        return self.get_all(query, (student_id,))

    def get_id_courses(self, id):
        query = """
            SELECT c.id
            FROM students_courses sc
            JOIN courses c ON sc.course_id = c.id
            WHERE sc.student_id = ?
        """
        return [row[0] for row in self.get_all(query, (id,))]

    def is_already_in(self, student_id, course_id):
        query = "SELECT 1 FROM students_courses WHERE student_id = ? AND course_id = ? LIMIT 1"
        return bool(self.get_one(query, (student_id, course_id)))

    def remove_student(self, student_id, course_id):
        query = "DELETE FROM students_courses WHERE student_id = ? AND course_id = ?"
        return self.execute(query, (student_id, course_id))

    def id_name(self):
        return self.get_all("SELECT id, name FROM courses ORDER BY name")
