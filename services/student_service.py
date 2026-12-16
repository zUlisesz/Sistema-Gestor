"""Casos de uso del estudiante: inscripcion y consulta de cursos."""


class StudentService:
    def __init__(self, student_course_repository):
        self.enrollments = student_course_repository

    @staticmethod
    def check_info(id_student, id_course):
        return (
            isinstance(id_student, int)
            and not isinstance(id_student, bool)
            and isinstance(id_course, int)
            and not isinstance(id_course, bool)
            and id_student > 0
            and id_course > 0
        )

    def enter_to_course(self, id_student, id_course):
        if not self.check_info(id_student, id_course):
            return False
        if self.enrollments.is_already_in(id_student, id_course):
            return False
        if not self.enrollments.look_for_course(id_course) or not self.enrollments.look_for_student(id_student):
            return False
        return bool(self.enrollments.register_student(id_student, id_course))

    def enroll(self, id_student, course_id_text):
        """Inscribe a partir del texto del formulario. Devuelve `(ok, mensaje)`."""
        try:
            course_id = int(str(course_id_text).strip())
        except ValueError:
            return False, "El id del curso debe ser numérico"
        if self.enter_to_course(id_student, course_id):
            return True, "Inscripción al curso completada correctamente"
        return False, "Id de curso inexistente o ya estás inscrito a este curso"

    def my_courses(self, student_id):
        """Filas `(id, nombre)` de los cursos del estudiante."""
        return self.enrollments.get_courses_of(student_id)

    def available_courses(self):
        return self.enrollments.id_name()

    def leave_course(self, student_id, course_id):
        return self.enrollments.remove_student(student_id, course_id)
