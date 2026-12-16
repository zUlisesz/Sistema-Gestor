"""Entidad de profesor."""

from dataclasses import dataclass

from .user import User


@dataclass(frozen=True)
class Teacher(User):
    pass
