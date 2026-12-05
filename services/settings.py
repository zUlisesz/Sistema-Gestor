"""Configuracion de infraestructura cargada desde variables de entorno."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class DatabaseSettings:
    path: str = "gestor.db"

    @classmethod
    def from_env(cls):
        return cls(path=os.getenv("GESTOR_DB_PATH", cls.path))
