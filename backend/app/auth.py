# -*- coding: utf-8 -*-
"""JWT authentication and password hashing."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import JWT_ALGORITHM, JWT_EXPIRE_MINUTES, SECRET_KEY, demo_mode_enabled
from app.database import Usuario, get_db, use_database

bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def create_access_token(data: dict[str, Any]) -> str:
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)
    return jwt.encode(payload, SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session | None = Depends(get_db),
) -> Usuario:
    if creds is None or not creds.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token requerido")
    try:
        payload = decode_token(creds.credentials)
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Token invalido")
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Token invalido o expirado") from exc

    if db is not None:
        user = db.query(Usuario).filter(Usuario.username == username, Usuario.activo.is_(True)).first()
        if user:
            return user

    if demo_mode_enabled(use_database()):
        from app.demo_users import get_demo_user

        demo = get_demo_user(username)
        if demo:
            return demo  # type: ignore[return-value]

    raise HTTPException(status_code=401, detail="Usuario no encontrado o inactivo")


def require_roles(*roles: str):
    def checker(user: Usuario = Depends(get_current_user)) -> Usuario:
        if user.rol not in roles and user.rol != "GERENTE_RENTAS":
            raise HTTPException(status_code=403, detail="Permiso denegado para su rol")
        return user

    return checker
