# -*- coding: utf-8 -*-
"""In-memory users for academic demo when PostgreSQL is offline."""
from __future__ import annotations

from dataclasses import dataclass

import bcrypt

# Fixed demo passwords (same as seed_users.py) — academic local use only
_PLAIN = [
    ("gerente.rentas", "Rentas2026!", "Gerente del Área de Rentas", "GERENTE_RENTAS"),
    ("fiscalizacion", "Fiscal2026!", "Subgerente de Fiscalización", "FISCALIZACION"),
    ("recaudacion", "Recaud2026!", "Subgerente de Recaudación", "RECAUDACION"),
    ("coactivo", "Coactivo2026!", "Subgerente de Coactivo", "COACTIVO"),
]


@dataclass
class DemoUser:
    id: int
    username: str
    password_hash: str
    nombre_completo: str
    rol: str
    activo: bool = True


_USERS: dict[str, DemoUser] | None = None


def _hash(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def _ensure() -> dict[str, DemoUser]:
    global _USERS
    if _USERS is None:
        _USERS = {}
        for i, (username, password, nombre, rol) in enumerate(_PLAIN, start=1):
            _USERS[username] = DemoUser(
                id=i,
                username=username,
                password_hash=_hash(password),
                nombre_completo=nombre,
                rol=rol,
                activo=True,
            )
    return _USERS


def authenticate_demo(username: str, password: str) -> DemoUser | None:
    user = _ensure().get(username.strip().lower())
    if not user or not user.activo:
        return None
    if not _verify(password, user.password_hash):
        return None
    return user


def get_demo_user(username: str) -> DemoUser | None:
    return _ensure().get(username.strip().lower())
