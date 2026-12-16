# Sistema Gestor

Aplicacion de escritorio para gestionar usuarios, cursos, inscripciones y
avisos por rol: administrador, profesor y estudiante.

## Arquitectura

Capas, de arriba abajo (cada una importa solo la inmediata inferior; `models/` lo usan todas):

```
views/  ->  services/  ->  repositories/  ->  database/
                     models/ (entidades)
```

- `views/`: interfaz Flet. `views/pages/` tiene una vista por ruta y `views/components/`
  las piezas reutilizables; `app.py` es el router y `session.py` el estado por pagina.
- `services/`: logica de negocio (validaciones, hashing, reglas de inscripcion...).
- `repositories/`: los unicos que ejecutan SQL (parametrizado, SQLite).
- `database/`: conexion, `schema.sql`, configuracion y datos demo (`seed.py`).
- `models/`: dataclasses inmutables, sin logica.
- `factory.py`: raiz de composicion; arma conexion -> repositorios -> servicios.
- `tests/`: servicios con repositorios falsos, repositorios sobre SQLite en memoria y
  una prueba que verifica la regla de capas.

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
