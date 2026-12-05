import sqlite3
import unittest

from controllers.login_controller import LoginController
from repositories.course_repository import CourseRepository
from repositories.student_course_repository import StudentCourseRepository
from repositories.student_repository import StudentRepository
from repositories.user_repository import UserRepository
from services.database import apply_schema
from services.seed import DEMO_PASSWORD, seed_demo


class SqliteRepositoriesTest(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys = ON")
        apply_schema(self.conn)
        self.assertTrue(seed_demo(self.conn))
        self.users = UserRepository(self.conn)
        self.students = StudentRepository(self.conn)
        self.courses = CourseRepository(self.conn)
        self.enrollments = StudentCourseRepository(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_seed_is_idempotent(self):
        self.assertFalse(seed_demo(self.conn))

    def test_login_with_demo_user(self):
        controller = LoginController(self.users)
        ok, _, role = controller.login("ADMIN@demo.com", DEMO_PASSWORD)
        self.assertTrue(ok)
        self.assertEqual(role, "admin")
        self.assertFalse(controller.login("admin@demo.com", "incorrecta1")[0])

    def test_sign_up_student_creates_student_data(self):
        controller = LoginController(self.users)
        ok, _ = controller.sign_up("Nuevo", "nuevo@demo.com", "password123", "student", "Fisica")
        self.assertTrue(ok)
        student = self.students.get_by_mail("nuevo@demo.com")
        self.assertEqual(student.career, "Fisica")
        self.assertFalse(controller.sign_up("Nuevo", "nuevo@demo.com", "password123", "student", "Fisica")[0])

    def test_student_average_filters(self):
        self.assertEqual({s.name for s in self.students.get_excellent()}, {"Ana Estudiante"})
        self.assertEqual({s.name for s in self.students.get_failed()}, {"Carla Estudiante"})
        self.assertEqual(len(self.students.get_approved()), 3)
        self.assertEqual(len(self.students.get_by_career("Computacion")), 2)

    def test_users_and_teachers(self):
        self.assertEqual(len(self.users.get_all_users()), 7)
        self.assertEqual(len(self.users.get_teachers_names()), 2)
        self.assertEqual(self.users.get_teacher_byMail("laura@demo.com").name, "Laura Profesora")
        self.assertIsNone(self.users.get_teacher_byMail("ana@demo.com"))

    def test_course_queries_and_notices(self):
        self.assertEqual(len(self.courses.get_courses_as_instance()), 3)
        course_id = self.courses.get_ids()[0]
        self.assertEqual(self.courses.get_teacher_of_the_course(course_id), "Laura Profesora")
        self.assertEqual(len(self.courses.get_belongers_to(course_id)), 2)
        self.courses.insert_post("Aviso", "Contenido", course_id)
        self.assertIn("Aviso", [notice[0] for notice in self.courses.get_notices(course_id)])

    def test_enrollment_roundtrip(self):
        diego = self.students.get_by_mail("diego@demo.com").id
        course_id = self.courses.get_ids()[0]
        self.assertFalse(self.enrollments.is_already_in(diego, course_id))
        self.enrollments.register_student(diego, course_id)
        self.assertTrue(self.enrollments.is_already_in(diego, course_id))
        self.assertIn(course_id, self.enrollments.get_id_courses(diego))
        self.enrollments.remove_student(diego, course_id)
        self.assertFalse(self.enrollments.is_already_in(diego, course_id))

    def test_remove_course_cascades(self):
        course_id = self.courses.get_ids()[0]
        self.courses.remove_course(course_id)
        count = self.conn.execute(
            "SELECT COUNT(*) FROM students_courses WHERE course_id = ?", (course_id,)
        ).fetchone()[0]
        self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main()
