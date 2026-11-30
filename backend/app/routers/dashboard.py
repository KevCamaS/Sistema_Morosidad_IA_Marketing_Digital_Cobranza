# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, Query

from app.auth import get_current_user
from app.database import Usuario, fetch_kpis

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/kpis")
def get_kpis(
    zona: str | None = Query(None),
    tipo_contribuyente: str | None = Query(None),
    user: Usuario = Depends(get_current_user),
):
    data = fetch_kpis(zona=zona, tipo_contribuyente=tipo_contribuyente)
    data["usuario"] = {"username": user.username, "rol": user.rol, "nombre": user.nombre_completo}
    if user.rol == "COACTIVO":
        data["por_zona"] = [z for z in data.get("por_zona", []) if z.get("tasa_morosidad_pct", 0) >= 50]
    return data
