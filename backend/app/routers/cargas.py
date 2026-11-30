# -*- coding: utf-8 -*-
"""Historial de cargas Excel — RF-06."""
from fastapi import APIRouter, Depends, Query

from app.auth import require_roles
from app.database import Usuario, fetch_historial_cargas

router = APIRouter(prefix="/api/cargas", tags=["cargas"])


@router.get("/historial")
def historial_cargas(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: Usuario = Depends(require_roles("GERENTE_RENTAS")),
):
    return fetch_historial_cargas(page=page, page_size=page_size)
