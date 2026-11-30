# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_user, verify_password
from app.database import Usuario, get_db_session, log_access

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
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db_session)):
    username = body.username.strip().lower()
    user = db.query(Usuario).filter(Usuario.username == username).first()
    ip = _client_ip(request)
    agent = request.headers.get("user-agent")

    if not user or not user.activo or not verify_password(body.password, user.password_hash):
        log_access(db, username=username, exito=False, ip_address=ip, user_agent=agent, evento="FALLO")
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    log_access(db, username=username, exito=True, usuario=user, ip_address=ip, user_agent=agent, evento="ENTRADA")
    token = create_access_token({"sub": user.username, "rol": user.rol, "uid": user.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "usuario": UserOut.model_validate(user),
    }


@router.post("/logout")
def logout(request: Request, user: Usuario = Depends(get_current_user), db: Session = Depends(get_db_session)):
    log_access(
        db,
        username=user.username,
        exito=True,
        usuario=user,
        ip_address=_client_ip(request),
        user_agent=request.headers.get("user-agent"),
        evento="SALIDA",
    )
    return {"ok": True}


@router.get("/me", response_model=UserOut)
def me(user: Usuario = Depends(get_current_user)):
    return user
