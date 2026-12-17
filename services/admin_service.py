"""Casos de uso exclusivos del administrador."""


class AdminService:
    def __init__(self, course_repository, user_repository):
        self.courses = course_repository
        self.users = user_repository

    def all_users(self):
        return self.users.get_all_users()

    def teachers(self):
        """Filas `(id, nombre)` de los profesores."""
        return self.users.get_teachers()

    def create_course(self, name, description, space, career):
        """Valida el formulario y crea el curso. Devuelve True si se creo."""
        try:
            space_value = int(str(space).strip())
        except ValueError:
            return False
        name, description = name.strip(), description.strip()
        if not name or not description or space_value <= 0 or not career:
            return False
        self.courses.new_course(name, description, space_value, career)
        return True

    def delete_course(self, course_id):
        return self.courses.remove_course(course_id)

    def assign_teacher(self, teacher_id, course_id):
        return self.courses.register_teacher(int(teacher_id), course_id)
