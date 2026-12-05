"""Fabrica de conexiones SQLite para la capa de persistencia."""

from pathlib import Path
import sqlite3

from .settings import DatabaseSettings

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


class DatabaseError(RuntimeError):
    """Error controlado al abrir la base de datos o aplicar el schema."""


def apply_schema(conn):
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.commit()


def connect_db(settings=None):
    """Abre una conexion SQLite, con claves foraneas activas y schema aplicado."""
    config = settings or DatabaseSettings.from_env()
    try:
        conn = sqlite3.connect(config.path, check_same_thread=False)
        conn.execute("PRAGMA foreign_keys = ON")
        apply_schema(conn)
        return conn
    except (sqlite3.Error, OSError) as error:
        raise DatabaseError(f"No fue posible abrir la base de datos: {error}") from error
