# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
python -m pip install -r requirements.txt          # flet==1.0.3 (pinned), bcrypt
python main.py                                     # run the desktop app (also: flet run / flet run --web)
python -m unittest discover -s tests -v            # all tests (SQLite in memory, no server needed)
python -m unittest tests.test_core.<Class>.<test>  # single test
```

There is no linter or build config beyond `pyproject.toml` (`[tool.flet]` metadata). A `.venv` exists locally.

The DB is SQLite. The file path comes from env var `GESTOR_DB_PATH` (default `gestor.db`; the app does not load `.env` itself). `connect_db()` (`database/connection.py`) applies `database/schema.sql` on every connection (`CREATE TABLE IF NOT EXISTS`) and enables `PRAGMA foreign_keys`. `main.py` runs `factory.init_database()` first (`database/seed.py`), which inserts demo users/courses only when `users` is empty (all demo passwords: `demo12345`). Delete `gestor.db` to reset.

## Architecture

Flet desktop app (Spanish-language UI/docs) in strict layers. **Each layer imports only the one directly below it**; `models/` can be imported by any layer; `factory.py` and `main.py` are the composition root and exempt. `tests/test_architecture.py` enforces this with an AST scan.

```
views/ -> services/ -> repositories/ -> database/        (models/ shared)
```

- **database/**: `connection.py` (`connect_db()` raises `DatabaseError`, a `RuntimeError`; `apply_schema`), `settings.py` (`DatabaseSettings` from env), `schema.sql`, `seed.py` (`seed_demo(conn)`).
- **models/**: frozen dataclasses only (`User(id, name, mail, password)` with `password` hidden from `repr`; `Student` adds `career`, `average`; `Teacher`, `Admin`; `Course(id, name, description, space, career)`). No methods, no DB, no formatting.
- **repositories/**: the only code that runs SQL. Extend `BaseRepository` (`repositories/base.py`): `execute()` auto-commits and rolls back on error, `get_one`/`get_all` for reads. Always parameterized `?` queries. They return rows or models, never UI text (e.g. "no teacher" is `None`, not a label).
- **services/**: business logic, one class per area (`AuthService`, `StudentService`, `TeacherService`, `CourseService`, `AdminService`). Repositories come in through the constructor (no defaults), which is how tests pass fakes. Form parsing/validation lives here (e.g. `StudentService.enroll(student_id, text)`, `AdminService.create_course(..., space_text, ...)`), returning `bool` or `(ok, message)`.
- **factory.py**: `build_services(connection=None) -> Services` (one shared connection for all repositories; `Services.close()` closes it if the factory opened it) and `init_database()`. `main.py` builds one `Services` per page and passes it to `views.app.main(page, services)`.
- **views/**: declarative Flet (`@ft.component`, `ft.use_state`, `ft.use_memo`, `ft.use_dialog`; no `page.update()` or control mutation).
  - `views/app.py`: `ft.Router(manage_views=True)` with routes `/`, `signup`, `student`, `teacher`, `admin`, `course/:course_id` (`ft.use_route_params()`); `Protected(child, roles)` redirects to `/` without a session or with the wrong role. Navigate with `page.navigate()`.
  - `views/session.py`: per-page state in `page.data` (`{"my_user", "services"}`): `get_services(page)`, `get_user`, `login`, `logout`, `role_of`. Never use module-level globals (shared between web clients).
  - `views/pages/`: one `XxxView()` per file; they get services with `session.get_services(page)` and never import repositories, `database` or `factory`.
  - `views/components/`: reusable, stateless-of-business pieces (one file each: `layout.py` with `page_view`/`top_bar`/`Sidebar`, `course_card.py`, `course_header.py`, `notices_list.py`, `data_table.py`, `form_dialog.py`), re-exported from `views/components/__init__.py`. `views/constants.py` holds form options.
  - Form fields are controlled (`value=` + `on_change` into `use_state`); dialogs are `ft.use_dialog(dialog_or_None)` driven by an `*_open` state; lists reload by bumping a `refresh` state used as a `use_memo` dependency.
- **UI style**: Estándar UI (`from standard import Standard as stx`, vendored in `standard/Standard/`; `views/__init__.py` adds `standard/` to `sys.path`). `views.app.main` calls `stx.setup_page`. Use `stx.*` components and color roles (`stx.ACCENT`, `stx.ERROR`…), never hex. `stx.Input/Select` keep their own state (reset with `key=`).
- **Tests** (no Flet): `tests/test_core.py` services with hand-written fake repositories; `tests/test_sqlite.py` real repositories and `build_services(conn)` on in-memory SQLite (schema + seed); `tests/test_architecture.py` layer rule.

`documentation/refactors/` holds dated refactor notes (in Spanish) describing past architectural decisions.
