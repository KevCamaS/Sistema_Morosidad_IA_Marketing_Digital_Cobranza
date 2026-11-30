# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_user, verify_password
from app.config import demo_mode_enabled
from app.database import Usuario, get_db, log_access, use_database

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    nombre_completo: str
    rol: str

    class Config:
        from_attributes = True


def _client_ip(request: Request) -> str | None:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client:
        return request.client.host
    return None


@router.post("/login")
def login(body: LoginRequest, request: Request, db: Session | None = Depends(get_db)):
    username = body.username.strip().lower()
    ip = _client_ip(request)
    agent = request.headers.get("user-agent")

    user = None
    if db is not None:
        user = db.query(Usuario).filter(Usuario.username == username).first()
        if user and user.activo and verify_password(body.password, user.password_hash):
            log_access(db, username=username, exito=True, usuario=user, ip_address=ip, user_agent=agent, evento="ENTRADA")
            token = create_access_token({"sub": user.username, "rol": user.rol, "uid": user.id})
            return {
                "access_token": token,
                "token_type": "bearer",
                "usuario": UserOut.model_validate(user),
                "demo_mode": False,
            }
        if user is not None:
            log_access(db, username=username, exito=False, ip_address=ip, user_agent=agent, evento="FALLO")
            raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    if demo_mode_enabled(use_database()):
        from app.demo_users import authenticate_demo

        demo = authenticate_demo(username, body.password)
        if demo:
            token = create_access_token({"sub": demo.username, "rol": demo.rol, "uid": demo.id})
            return {
                "access_token": token,
                "token_type": "bearer",
                "usuario": UserOut(
                    id=demo.id,
                    username=demo.username,
                    nombre_completo=demo.nombre_completo,
                    rol=demo.rol,
                ),
                "demo_mode": True,
            }

    raise HTTPException(status_code=401, detail="Credenciales incorrectas")


@router.post("/logout")
def logout(request: Request, user: Usuario = Depends(get_current_user), db: Session | None = Depends(get_db)):
    if db is not None and hasattr(user, "id"):
        try:
            log_access(
                db,
                username=user.username,
                exito=True,
                usuario=user if isinstance(user, Usuario) else None,
                ip_address=_client_ip(request),
                user_agent=request.headers.get("user-agent"),
                evento="SALIDA",
            )
        except Exception:
            pass
    return {"ok": True}


@router.get("/me", response_model=UserOut)
def me(user: Usuario = Depends(get_current_user)):
    return UserOut(
        id=user.id,
        username=user.username,
        nombre_completo=user.nombre_completo,
        rol=user.rol,
    )
