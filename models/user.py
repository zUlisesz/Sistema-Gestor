"""Entidad base de usuario."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class User:
    id: int
    name: str
    mail: str
    password: str = field(repr=False)  # hash bcrypt; nunca aparece en repr
