# Migracion a Flet 1.0.3 declarativo

Fecha de creacion: 2026-12-05

## Descripcion

Las vistas eran imperativas: creaban controles, los mutaban y llamaban a
`page.update()`, y `ClassroomApp` reconstruia `page.views` a mano en cada cambio
de ruta. Se migro al modelo declarativo de Flet y se fijo `flet==1.0.3`
(la version del `.venv`).

## Cambios

- `views/app.py`: `App` con `ft.Router(manage_views=True)`; `Protected(child, roles)`
  como guard de sesion y rol; `main` usa `page.render_views(App)`. Se eliminaron
  `ClassroomApp`, `on_route_change`, `on_view_pop` y el render inicial manual.
- `views/session.py` (nuevo): sesion en `page.data`, por pagina.
- `views/components.py` (nuevo): `CourseCard`, `top_bar`, `data_table`, `course_rows`
  (antes duplicados en admin/student/teacher).
- `views/*_view.py`: cada vista es un `@ft.component` con `use_state`; los
  `BottomSheet`/`AlertDialog` pasan a `ft.use_dialog`; las listas se recargan con un
  contador `refresh`.
- `requirements.txt` y `pyproject.toml`: `flet==1.0.3`.
- `main.py` y `controllers/`, `repositories/`, `models/`, `services/` no cambian.

## Notas y correcciones de paso

- En Flet 1.0.3 el evento del `Dropdown` es `on_select`; `on_change` no existe, por
  lo que el dropdown de carrera del registro nunca aparecia. Ahora funciona.
- La app fuerza `ThemeMode.LIGHT`: los colores de las vistas asumen fondo claro y con
  tema oscuro del sistema el texto quedaba palido.
- Una sesion global de modulo se compartia entre clientes en modo web; se mantiene en
  `page.data`. El guard ahora tambien valida el rol (antes un profesor podia abrir
  `/admin` con solo tener sesion).
- El web mode del `.venv` falla porque `fastapi` 0.165 ya no acepta `openapi_prefix`,
  que usa `flet-web` 1.0.3. Para probarlo en navegador se uso `fastapi==0.115.14`
  en un venv aparte.

## Pendiente

- Verificado en navegador: login, rutas protegidas, admin (crear curso), profesor
  (publicar aviso), estudiante (inscribirse) y vista de curso. Sin verificar a mano:
  registro, "Ver cursos disponibles", asignar profesor y eliminar/abandonar curso.
