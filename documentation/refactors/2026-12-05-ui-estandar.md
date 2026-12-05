# Refactor: UI con el Estándar UI (2026-12-05)

Las vistas pasan de controles nativos con colores hex a `Standard` (`import Standard as stx`, v0.1.0b1): tema claro/oscuro (`stx.setup_page`, `DarkModeSwitch`), roles de color, `stx.Card/Button/Input/Select/DataTable/ListItem/Modal`.

## Decisiones
- **Sin copiar `Standard/`**: en macOS `Standard/` y `standard/` son la misma carpeta, así que el paquete se usa desde `standard/Standard/` añadiendo `standard/` a `sys.path` en `views/__init__.py`.
- `BottomSheet` → `form_dialog` (`ft.AlertDialog` con formulario) en `views/components.py`, porque `stx.Modal` solo admite un mensaje de texto.
- `stx.Input/Select` guardan su propio estado: para vaciarlos tras registrarse se cambia su `key`.
- `top_bar` devuelve un `ft.AppBar` (`View(appbar=...)`); `data_table` usa `stx.DataTable`.
- Sin cambios en controllers, repositories, models, services ni tests.

## Verificación
Tests (12) OK; en Chrome (web): login, vista admin, diálogo de agregar curso y vista de curso, sin errores de consola.
Pendiente de revisar a mano: modo oscuro, signup, teacher/student, inscripción, asignar profesor, avisos y eliminar/abandonar curso.
