# -*- coding: utf-8 -*-
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.auth import require_roles
from app.config import UPLOAD_DIR
from app.database import Usuario
from app.services.upload_jobs import get_job, start_upload_job

router = APIRouter(prefix="/api/upload", tags=["upload"])

ALLOWED = {".xlsx", ".xls"}
MAX_BYTES = 25 * 1024 * 1024


@router.get("/estado")
def upload_status(user: Usuario = Depends(require_roles("GERENTE_RENTAS"))):
    return get_job()


@router.post("")
async def upload_excel(
    file: UploadFile = File(...),
    user: Usuario = Depends(require_roles("GERENTE_RENTAS")),
):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(status_code=400, detail="Solo se aceptan archivos Excel (.xlsx, .xls)")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest = UPLOAD_DIR / f"{uuid.uuid4().hex}{suffix}"
    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(status_code=400, detail="El archivo no debe superar 25 MB")
    dest.write_bytes(content)

    started = start_upload_job(dest, usuario=user.username, nombre_archivo=file.filename or dest.name)
    if not started.get("ok"):
        raise HTTPException(status_code=409, detail=started.get("detalle"))

    return {
        "estado": "EN_PROCESO",
        "archivo_original": file.filename,
        "mensaje": "Archivo recibido. El sistema está limpiando datos, cargando PostgreSQL y generando predicciones.",
    }
