# -*- coding: utf-8 -*-
"""Gestión de usuarios e historial de accesos (solo Gerente de Rentas)."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth import hash_password, require_roles
from app.config import demo_mode_enabled
from app.database import HistorialAcceso, Usuario, get_db, get_db_session, use_database
from app.demo_users import _ensure as ensure_demo_users

router = APIRouter(prefix="/api/usuarios", tags=["usuarios"])

ASSIGNABLE_ROLES = ("FISCALIZACION", "RECAUDACION", "COACTIVO")
MANAGER_ROLE = "GERENTE_RENTAS"


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)
    nombre_completo: str = Field(min_length=3, max_length=150)
    rol: str


class UserUpdate(BaseModel):
    nombre_completo: str | None = None
    rol: str | None = None
    activo: bool | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserOut(BaseModel):
    id: int
    username: str
    nombre_completo: str
    rol: str
    activo: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AccessLogOut(BaseModel):
    id: int
    usuario_id: int | None
    username: str
    nombre_completo: str | None
    rol: str | None
    ip_address: str | None
    user_agent: str | None
    exito: bool
    evento: str
    fecha_acceso: datetime

    class Config:
        from_attributes = True


def _demo_user_list() -> list[UserOut]:
    users = ensure_demo_users()
    return [
        UserOut(
            id=u.id,
            username=u.username,
            nombre_completo=u.nombre_completo,
            rol=u.rol,
            activo=u.activo,
            created_at=datetime.utcnow(),
        )
        for u in users.values()
    ]


@router.get("", response_model=list[UserOut])
def list_users(
    db: Session | None = Depends(get_db),
    _: Usuario = Depends(require_roles(MANAGER_ROLE)),
):
    if db is not None:
        return db.query(Usuario).order_by(Usuario.id).all()
    if demo_mode_enabled(use_database()):
        return _demo_user_list()
    raise HTTPException(status_code=503, detail="Base de datos no disponible")


@router.post("", response_model=UserOut, status_code=201)
def create_user(
    body: UserCreate,
    db: Session | None = Depends(get_db),
    _: Usuario = Depends(require_roles(MANAGER_ROLE)),
):
    if db is None:
        raise HTTPException(
            status_code=503,
            detail="Crear usuarios requiere PostgreSQL. En modo demo use las cuentas predefinidas.",
        )
    rol = body.rol.strip().upper()
    if rol not in ASSIGNABLE_ROLES:
        raise HTTPException(
            status_code=400,
            detail=f"Rol no permitido. Use: {', '.join(ASSIGNABLE_ROLES)}",
        )

    username = body.username.strip().lower()
    if db.query(Usuario).filter(Usuario.username == username).first():
        raise HTTPException(status_code=409, detail="El nombre de usuario ya existe")

    user = Usuario(
        username=username,
        password_hash=hash_password(body.password),
        nombre_completo=body.nombre_completo.strip(),
        rol=rol,
        activo=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.patch("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    body: UserUpdate,
    db: Session = Depends(get_db_session),
    current: Usuario = Depends(require_roles(MANAGER_ROLE)),
):
    user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if user.id == current.id and body.activo is False:
        raise HTTPException(status_code=400, detail="No puede desactivar su propia cuenta")
    if user.rol == MANAGER_ROLE and user.id != current.id:
        raise HTTPException(status_code=403, detail="No puede modificar a otro gerente")

    if body.nombre_completo is not None:
        user.nombre_completo = body.nombre_completo.strip()
    if body.rol is not None:
        rol = body.rol.strip().upper()
        if user.rol == MANAGER_ROLE:
            raise HTTPException(status_code=400, detail="No puede cambiar el rol del gerente")
        if rol not in ASSIGNABLE_ROLES:
            raise HTTPException(status_code=400, detail="Rol no permitido")
        user.rol = rol
    if body.activo is not None:
        user.activo = body.activo
    if body.password:
        user.password_hash = hash_password(body.password)

    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db_session),
    current: Usuario = Depends(require_roles(MANAGER_ROLE)),
):
    user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if user.id == current.id:
        raise HTTPException(status_code=400, detail="No puede eliminar su propia cuenta")
    if user.rol == MANAGER_ROLE:
        raise HTTPException(status_code=403, detail="No puede eliminar al gerente del área")
    db.delete(user)
    db.commit()
    return None


@router.get("/historial-accesos")
def list_access_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session | None = Depends(get_db),
    _: Usuario = Depends(require_roles(MANAGER_ROLE)),
):
    if db is None:
        return {
            "items": [],
            "total": 0,
            "page": page,
            "page_size": page_size,
            "pages": 1,
            "demo_mode": True,
            "mensaje": "Historial de accesos disponible con PostgreSQL.",
        }
    total = db.query(HistorialAcceso).count()
    rows = (
        db.query(HistorialAcceso)
        .order_by(HistorialAcceso.fecha_acceso.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": [AccessLogOut.model_validate(r) for r in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": max(1, (total + page_size - 1) // page_size),
    }
