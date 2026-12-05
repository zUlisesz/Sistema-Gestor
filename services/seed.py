"""Datos demo para previsualizar la aplicacion."""

from datetime import date

from .database import connect_db

DEMO_PASSWORD = "demo12345"

USERS = [
    ("Admin Demo", "admin@demo.com", "admin"),
    ("Laura Profesora", "laura@demo.com", "teacher"),
    ("Mario Profesor", "mario@demo.com", "teacher"),
    ("Ana Estudiante", "ana@demo.com", "student"),
    ("Beto Estudiante", "beto@demo.com", "student"),
    ("Carla Estudiante", "carla@demo.com", "student"),
    ("Diego Estudiante", "diego@demo.com", "student"),
]
STUDENT_DATA = {
    "ana@demo.com": ("Computacion", 9.7),
    "beto@demo.com": ("Computacion", 7.5),
    "carla@demo.com": ("Matematicas", 5.2),
    "diego@demo.com": ("Matematicas", 8.4),
}
COURSES = [
    ("Programacion I", "Fundamentos de programacion", 30, "Computacion", "laura@demo.com"),
    ("Calculo", "Limites y derivadas", 25, "Matematicas", "mario@demo.com"),
    ("Bases de datos", "Modelo relacional y SQL", 20, "Computacion", "laura@demo.com"),
]
ENROLLMENTS = [
    ("ana@demo.com", "Programacion I"),
    ("beto@demo.com", "Programacion I"),
    ("carla@demo.com", "Calculo"),
    ("diego@demo.com", "Calculo"),
    ("ana@demo.com", "Bases de datos"),
]
NOTICES = [
    ("Bienvenida", "Bienvenidos al curso.", "Programacion I"),
    ("Primer examen", "El examen sera la proxima semana.", "Calculo"),
]


def seed_demo(conn):
    """Inserta datos demo solo si la tabla users esta vacia. Devuelve True si sembro."""
    if conn.execute("SELECT 1 FROM users LIMIT 1").fetchone():
        return False
    import bcrypt

    hashed = bcrypt.hashpw(DEMO_PASSWORD.encode(), bcrypt.gensalt()).decode()
    ids = {}
    for name, mail, rol in USERS:
        cur = conn.execute(
            "INSERT INTO users(name, mail, password, rol) VALUES (?, ?, ?, ?)",
            (name, mail, hashed, rol),
        )
        ids[mail] = cur.lastrowid
    for mail, (career, average) in STUDENT_DATA.items():
        conn.execute(
            "INSERT INTO student_data(user_id, career, average) VALUES (?, ?, ?)",
            (ids[mail], career, average),
        )
    course_ids = {}
    for name, description, space, career, teacher in COURSES:
        cur = conn.execute(
            "INSERT INTO courses(name, description, space, career) VALUES (?, ?, ?, ?)",
            (name, description, space, career),
        )
        course_ids[name] = cur.lastrowid
        conn.execute(
            "INSERT INTO teachers_courses(teacher_id, course_id) VALUES (?, ?)",
            (ids[teacher], cur.lastrowid),
        )
    for mail, course in ENROLLMENTS:
        conn.execute(
            "INSERT INTO students_courses(student_id, course_id) VALUES (?, ?)",
            (ids[mail], course_ids[course]),
        )
    for name, content, course in NOTICES:
        conn.execute(
            "INSERT INTO notices(name, content, course_id, date) VALUES (?, ?, ?, ?)",
            (name, content, course_ids[course], date.today().isoformat()),
        )
    conn.commit()
    return True


def seed_default_database():
    conn = connect_db()
    try:
        return seed_demo(conn)
    finally:
        conn.close()
