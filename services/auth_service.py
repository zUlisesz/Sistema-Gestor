"""Autenticacion y registro de usuarios."""

import re


class AuthService:
    EMAIL_PATTERN = re.compile(r"^[\w.\-+]+@[\w.\-]+\.[A-Za-z]{2,}$")
    ALLOWED_ROLES = {"admin", "student", "teacher"}

    def __init__(self, user_repository, student_repository):
        self.users = user_repository
        self.students = student_repository

    @staticmethod
    def _bcrypt():
        try:
            import bcrypt
        except ModuleNotFoundError as error:
            raise RuntimeError("Falta la dependencia bcrypt. Instala requirements.txt.") from error
        return bcrypt

    @staticmethod
    def _normalize(mail):
        return mail.strip().lower()

    def existing_user(self, mail):
        return self.users.existing_mail(self._normalize(mail))

    def is_password_correct(self, mail, password):
        normalized_mail = self._normalize(mail)
        if not self.existing_user(normalized_mail):
            return False, "Usuario no registrado. Crea una cuenta antes de iniciar sesion."
        user_data = self.users.get_mail_pass(normalized_mail)
        if not user_data:
            return False, "Error al recuperar los datos del usuario."
        bcrypt = self._bcrypt()
        stored_password = user_data[1]
        stored_password = stored_password.encode() if isinstance(stored_password, str) else stored_password
        valid = bcrypt.checkpw(password.encode(), stored_password)
        return (True, "Contrasena correcta") if valid else (False, "Contrasena incorrecta")

    def load_profile(self, mail, rol):
        """Entidad del usuario segun su rol (`Student`, `Teacher` o `Admin`), o None."""
        if rol == "student":
            return self.students.get_by_mail(mail)
        if rol == "teacher":
            return self.users.get_teacher_byMail(mail)
        if rol == "admin":
            return self.users.get_admin_byMail(mail)
        return None

    def login(self, mail, password):
        """Devuelve `(ok, mensaje, rol, usuario)`."""
        mail, password = mail.strip(), password.strip()
        if not mail or not password:
            return False, "Por favor, llena todos los campos.", None, None
        success, message = self.is_password_correct(mail, password)
        if not success:
            return False, message, None, None
        normalized_mail = self._normalize(mail)
        role = self.users.get_rol(normalized_mail)
        user = self.load_profile(normalized_mail, role)
        if user is None:
            return False, "No se pudo cargar el perfil del usuario.", None, None
        return True, f"Inicio de sesion exitoso como {role}", role, user

    def correct_data(self, name, mail, password, rol):
        return (
            isinstance(name, str)
            and bool(name.strip())
            and isinstance(mail, str)
            and bool(self.EMAIL_PATTERN.fullmatch(mail.strip()))
            and isinstance(password, str)
            and len(password) >= 8
            and rol in self.ALLOWED_ROLES
        )

    def sign_up(self, name, mail, password, rol, career=None):
        if not self.correct_data(name, mail, password, rol):
            return False, "Datos invalidos para el registro."
        if rol == "student" and (not isinstance(career, str) or not career.strip()):
            return False, "La carrera es obligatoria para estudiantes."

        normalized_mail = self._normalize(mail)
        if self.existing_user(normalized_mail):
            return False, "Usuario ya registrado."

        bcrypt = self._bcrypt()
        hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        self.users.create_user(
            name.strip(),
            normalized_mail,
            hashed_password,
            rol,
            career.strip() if rol == "student" else None,
        )
        return True, "Usuario registrado exitosamente."
