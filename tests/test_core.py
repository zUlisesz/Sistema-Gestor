"""Pruebas unitarias de modelos y servicios con repositorios falsos."""
import unittest

from models.student import Student
from services.admin_service import AdminService
from services.auth_service import AuthService
from services.student_service import StudentService
from services.teacher_service import TeacherService


class FakeUserRepository:
    def existing_mail(self, mail):
        return mail == "existente@example.com"


class FakeStudentRepository:
    def name_byMail(self, mail):
        return "Ana"

    def get_by_mail(self, mail):
        return Student(1, "Ana", mail, "hash", "Computacion")


class FakeStudentCourseRepository:
    def __init__(self):
        self.registered = []

    def is_already_in(self, student_id, course_id):
        return (student_id, course_id) in self.registered

    def look_for_course(self, course_id):
        return course_id == 10

    def look_for_student(self, student_id):
        return student_id == 1

    def register_student(self, student_id, course_id):
        self.registered.append((student_id, course_id))
        return 1

    def remove_student(self, student_id, course_id):
        return 1


class FakeCourseRepository:
    def __init__(self):
        self.created = []
        self.posts = []

    def new_course(self, name, description, space, career):
        self.created.append((name, description, space, career))
        return 1

    def insert_post(self, name, content, course_id):
        self.posts.append((name, content, course_id))
        return 1


class CoreTests(unittest.TestCase):
    def test_user_repr_never_exposes_password(self):
        student = Student(1, "Ana", "ana@example.com", "hash-secreto", "Computacion")
        self.assertNotIn("hash-secreto", repr(student))

    def test_login_validation_is_independent_from_database(self):
        controller = AuthService(FakeUserRepository(), FakeStudentRepository())
        self.assertTrue(controller.correct_data("Ana", "ana@example.com", "secreto123", "student"))
        self.assertFalse(controller.correct_data(" ", "ana@example.com", "secreto123", "student"))
        self.assertFalse(controller.correct_data("Ana", "correo-invalido", "secreto123", "student"))
        self.assertFalse(controller.existing_user("nueva@example.com"))

    def test_student_registration_returns_boolean(self):
        courses = FakeStudentCourseRepository()
        service = StudentService(courses)
        self.assertTrue(service.enter_to_course(1, 10))
        self.assertFalse(service.enter_to_course(1, 10))
        self.assertFalse(service.enter_to_course("1", 10))

    def test_enroll_parses_form_text(self):
        service = StudentService(FakeStudentCourseRepository())
        self.assertFalse(service.enroll(1, "abc")[0])
        self.assertTrue(service.enroll(1, " 10 ")[0])

    def test_empty_login_fields_are_rejected(self):
        service = AuthService(FakeUserRepository(), FakeStudentRepository())
        self.assertFalse(service.login("  ", "x")[0])

    def test_admin_create_course_validates_form(self):
        courses = FakeCourseRepository()
        service = AdminService(courses, FakeUserRepository())
        self.assertFalse(service.create_course("Py", "Base", "treinta", "Computacion"))
        self.assertFalse(service.create_course("Py", "Base", "0", "Computacion"))
        self.assertFalse(service.create_course("Py", "Base", "30", None))
        self.assertTrue(service.create_course(" Py ", "Base", "30", "Computacion"))
        self.assertEqual(courses.created, [("Py", "Base", 30, "Computacion")])

    def test_teacher_notice_requires_title_and_content(self):
        courses = FakeCourseRepository()
        service = TeacherService(courses)
        self.assertFalse(service.publish_notice(" ", "texto", 1))
        self.assertTrue(service.publish_notice("Aviso", " texto ", 1))
        self.assertEqual(courses.posts, [("Aviso", "texto", 1)])


if __name__ == "__main__":
    unittest.main()
