"""Entidad de administrador."""

from dataclasses import dataclass

from .user import User


@dataclass(frozen=True)
class Admin(User):
    pass
