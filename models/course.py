"""Entidad de curso."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Course:
    id: int
    name: str
    description: str
    space: int
    career: str
