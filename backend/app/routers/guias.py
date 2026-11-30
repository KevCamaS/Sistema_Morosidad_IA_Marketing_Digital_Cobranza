# -*- coding: utf-8 -*-
"""Descarga de guias PDF por rol (archivos empaquetados con el backend)."""
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.auth import get_current_user
from app.config import BASE_DIR
from app.database import Usuario

router = APIRouter(prefix="/api/guias", tags=["guias"])

GUIDES_BY_ROLE = {
    "GERENTE_RENTAS": "01_Guia_Rapida_Gerente_Rentas.pdf",
    "FISCALIZACION": "02_Guia_Rapida_Fiscalizacion.pdf",
    "RECAUDACION": "03_Guia_Rapida_Recaudacion.pdf",
    "COACTIVO": "04_Guia_Rapida_Coactivo.pdf",
}

SEARCH_DIRS = (
    BASE_DIR / "static" / "guias",
    BASE_DIR.parent / "docs",
)


def _get_guide_path_for_role(rol: str) -> Path:
    filename = GUIDES_BY_ROLE.get(rol)
    if not filename:
        raise HTTPException(status_code=404, detail="No existe una guia configurada para su rol.")
    for folder in SEARCH_DIRS:
        path = folder / filename
        if path.exists():
            return path
    raise HTTPException(
        status_code=404,
        detail=f"No se encontro el archivo de guia: {filename}",
    )


@router.get("/usuario.pdf")
def download_user_guide(user: Usuario = Depends(get_current_user)):
    guide_path = _get_guide_path_for_role(user.rol)
    return FileResponse(
        guide_path,
        media_type="application/pdf",
        filename=guide_path.name,
    )
