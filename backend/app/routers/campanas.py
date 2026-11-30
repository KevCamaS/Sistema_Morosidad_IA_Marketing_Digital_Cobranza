# -*- coding: utf-8 -*-
"""API campañas de marketing digital de cobranza (Option A)."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.auth import get_current_user, require_roles
from app.database import Usuario
from app.services import campaigns as camp_svc

router = APIRouter(prefix="/api/campanas", tags=["campanas"])


class CampanaCreate(BaseModel):
    nombre: str = Field(default="Campaña IA cobranza", max_length=120)
    niveles: list[str] | None = None
    zonas: list[str] | None = None
    canal: str | None = None
    limit: int = Field(default=40, ge=1, le=200)
    use_llm: bool = True


@router.get("/segmentos")
def segmentos(user: Usuario = Depends(get_current_user)) -> dict[str, Any]:
    _ = user
    return camp_svc.list_segments()


@router.get("")
def listar(user: Usuario = Depends(get_current_user)) -> dict[str, Any]:
    _ = user
    items = camp_svc.list_campaigns()
    return {"items": items, "total": len(items)}


@router.get("/{campana_id}")
def detalle(campana_id: str, user: Usuario = Depends(get_current_user)) -> dict[str, Any]:
    _ = user
    c = camp_svc.get_campaign(campana_id)
    if not c:
        raise HTTPException(status_code=404, detail="Campaña no encontrada")
    return c


@router.post("")
def crear(
    body: CampanaCreate,
    user: Usuario = Depends(require_roles("GERENTE_RENTAS", "RECAUDACION", "FISCALIZACION")),
) -> dict[str, Any]:
    return camp_svc.create_campaign(
        nombre=body.nombre,
        niveles=body.niveles,
        zonas=body.zonas,
        canal=body.canal,
        limit=body.limit,
        use_llm=body.use_llm,
        creado_por=getattr(user, "username", "demo"),
    )
