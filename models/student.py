"""Entidad de estudiante."""

from dataclasses import dataclass

from .user import User


@dataclass(frozen=True)
class Student(User):
    career: str
    average: float | None = None
