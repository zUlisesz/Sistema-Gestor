"""Consultas y comandos de usuarios; construye la entidad segun el rol."""

from models.administrador import Admin
from models.teacher import Teacher

from .base import BaseRepository


class UserRepository(BaseRepository):
    def get_mail_pass(self, mail):
        return self.get_one("SELECT mail, password FROM users WHERE mail = ?", (mail,))

    def get_id(self, mail):
        row = self.get_one("SELECT id FROM users WHERE mail = ?", (mail,))
        return row[0] if row else None

    def existing_mail(self, mail):
        return bool(self.get_one("SELECT 1 FROM users WHERE mail = ? LIMIT 1", (mail,)))

    def get_rol(self, mail):
        row = self.get_one("SELECT rol FROM users WHERE mail = ?", (mail,))
        return row[0] if row else None

    def create_user(self, name, mail, password_hash, rol, career=None):
        """Inserta el usuario (y su `student_data` si se da `career`) en una sola transaccion."""
        try:
            self.cursor.execute(
                "INSERT INTO users(name, mail, password, rol) VALUES (?, ?, ?, ?)",
                (name, mail, password_hash, rol),
            )
            user_id = self.cursor.lastrowid
            if career is not None:
                self.cursor.execute(
                    "INSERT INTO student_data(user_id, career) VALUES (?, ?)",
                    (user_id, career),
                )
            self.conn.commit()
            return user_id
        except Exception:
            self.conn.rollback()
            raise

    def get_all_users(self):
        """No devuelve hashes de contrasena."""
        return self.get_all("SELECT id, name, mail, rol FROM users")

    def get_teachers(self):
        """Filas `(id, name)` de los profesores, ordenadas por nombre."""
        return self.get_all("SELECT id, name FROM users WHERE rol = ? ORDER BY name", ("teacher",))

    def get_teacher_byMail(self, mail):
        row = self.get_one(
            "SELECT id, name, mail, password FROM users WHERE mail = ? AND rol = ?",
            (mail, "teacher"),
        )
        return Teacher(*row) if row else None

    def get_admin_byMail(self, mail):
        row = self.get_one(
            "SELECT id, name, mail, password FROM users WHERE mail = ? AND rol = ?",
            (mail, "admin"),
        )
        return Admin(*row) if row else None
