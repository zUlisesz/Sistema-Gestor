# Sistema Gestor

Aplicacion de escritorio para gestionar usuarios, cursos, inscripciones y
avisos por rol: administrador, profesor y estudiante.

## Arquitectura

- `views/`: interfaz Flet y eventos de usuario.
- `controllers/`: casos de uso y reglas de coordinacion.
- `repositories/`: acceso parametrizado a SQLite.
- `models/`: entidades del dominio.
- `services/`: configuracion, conexion SQLite (`schema.sql`) y datos demo (`seed.py`).
- `tests/`: pruebas unitarias con fakes y pruebas de repositorios sobre SQLite en memoria.

## Ejecucion

1. Instala dependencias con `python -m pip install -r requirements.txt`.
2. Ejecuta `python main.py` desde esta carpeta.

La primera vez se crea `gestor.db` con el schema y datos demo. La ruta se puede
cambiar con la variable `GESTOR_DB_PATH` (ver `.env.example`).

Usuarios demo (contrasena `demo12345`): `admin@demo.com`, `laura@demo.com`
(profesora), `mario@demo.com` (profesor), `ana@demo.com`, `beto@demo.com`,
`carla@demo.com` y `diego@demo.com` (estudiantes). Para reiniciar los datos,
borra `gestor.db`.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

La app sigue el punto de entrada `main.py` de Flet y puede ejecutarse también
con `flet run` o `flet run --web`.
