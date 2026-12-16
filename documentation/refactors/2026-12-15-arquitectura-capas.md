# Arquitectura por capas estricta

Fecha de creacion: 2026-12-15

## Descripcion

Las capas estaban mezcladas: `controllers/` hacia de servicio, `services/` solo
tenia infraestructura de BD, un controller ejecutaba SQL directo, los
repositorios devolvian textos de interfaz y las vistas creaban controllers,
parseaban formularios y decidian que perfil cargar al iniciar sesion. Se
reorganizo sin agregar funcionalidad.

```
views/ -> services/ -> repositories/ -> database/      (models/ lo usan todas)
```

Cada capa importa solo la inmediata inferior. `factory.py` y `main.py` son la
raiz de composicion. `tests/test_architecture.py` verifica la regla.

## Cambios

- `database/` (nuevo): `connection.py`, `settings.py`, `schema.sql` y `seed.py`,
  movidos desde `services/`. `seed_default_database()` pasa a `factory.init_database()`.
- `models/`: dataclasses inmutables sin metodos (`show_myself`, setters y
  `Course.teacher` eliminados). `User.password` no sale en `repr`.
- `controllers/` eliminado; su logica vive en `services/`:
  `AuthService` (login + carga del perfil por rol, registro), `StudentService`,
  `TeacherService`, `CourseService`, `AdminService`. Los repositorios se inyectan
  siempre por constructor.
- Logica movida de vistas a servicios: validacion de campos vacios del login,
  parseo del id en la inscripcion, parseo/validacion del cupo al crear curso,
  validacion del aviso, union de ids y nombres de cursos del estudiante.
- `repositories/`: `UserRepository.create_user()` (los dos `INSERT` del registro,
  ahora en una transaccion); `get_teachers()` devuelve filas `(id, name)` en vez
  de textos `"id - name"`; `get_teacher_of_the_course()` devuelve `None` en vez de
  `"Docente no asignado"`; `StudentCourseRepository.get_courses_of()`.
  Se elimino el alias `studentCouse_repository.py`.
- `factory.py` (nuevo): `build_services(connection=None)` arma una conexion
  compartida, los repositorios y el contenedor `Services`.
- `main.py`: un `Services` por pagina (`page.on_close` lo cierra), que se pasa a
  `views.app.main(page, services)` y se guarda en `page.data["services"]`.
- `views/`: `views/pages/` (una vista por ruta) y `views/components/` (un archivo
  por componente: layout, tarjeta de curso, cabecera de curso, avisos, tabla,
  dialogo). `views/constants.py` con carreras y roles. Las vistas ya no importan
  repositorios ni `database`.
- `tests/`: actualizados a servicios; nuevos casos de validacion y
  `test_architecture.py`.
