# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response

from app.auth import get_current_user, require_roles
from app.database import Usuario, fetch_predicciones, fetch_predicciones_resumen
from app.services.export_reports import (
    export_predicciones_csv,
    export_predicciones_pdf,
    export_predicciones_xlsx,
)
from app.services.predictions import ensure_predictions_if_needed, predictions_unavailable_reason, run_predictions_batch

router = APIRouter(prefix="/api/predicciones", tags=["predicciones"])


def _export_params(nivel_riesgo: str | None, user: Usuario) -> str | None:
    if user.rol == "COACTIVO":
        return "ALTO"
    return nivel_riesgo


@router.get("/resumen")
def resumen_predicciones(user: Usuario = Depends(get_current_user)):
    ensure_predictions_if_needed()
    data = fetch_predicciones_resumen()
    if user.rol == "COACTIVO":
        alto = data["distribucion"].get("ALTO", 0)
        data["distribucion"] = {"ALTO": alto, "MEDIO": 0, "BAJO": 0}
        data["total"] = alto
        data["por_zona"] = [z for z in data["por_zona"] if z.get("nivel_riesgo") == "ALTO"]
    return data


@router.get("")
def list_predicciones(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    user: Usuario = Depends(get_current_user),
):
    ensure_predictions_if_needed()
    nivel = "ALTO" if user.rol == "COACTIVO" else None
    return fetch_predicciones(page=page, page_size=page_size, nivel_riesgo=nivel)


@router.get("/export/csv")
def export_csv(
    nivel_riesgo: str | None = Query(None),
    zona: str | None = Query(None),
    user: Usuario = Depends(get_current_user),
):
    ensure_predictions_if_needed()
    nivel = _export_params(nivel_riesgo, user)
    content = export_predicciones_csv(nivel_riesgo=nivel, zona=zona)
    return Response(
        content=content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="predicciones_morosidad.csv"'},
    )


@router.get("/export/xlsx")
def export_xlsx(
    nivel_riesgo: str | None = Query(None),
    zona: str | None = Query(None),
    user: Usuario = Depends(get_current_user),
):
    ensure_predictions_if_needed()
    nivel = _export_params(nivel_riesgo, user)
    content = export_predicciones_xlsx(nivel_riesgo=nivel, zona=zona)
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="predicciones_morosidad.xlsx"'},
    )


@router.get("/export/pdf")
def export_pdf(
    nivel_riesgo: str | None = Query(None),
    zona: str | None = Query(None),
    user: Usuario = Depends(get_current_user),
):
    ensure_predictions_if_needed()
    nivel = _export_params(nivel_riesgo, user)
    content = export_predicciones_pdf(
        nivel_riesgo=nivel,
        zona=zona,
        generado_por=user.nombre_completo or user.username,
    )
    return Response(
        content=content,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="informe_predicciones_morosidad.pdf"'},
    )


@router.post("/ejecutar")
def ejecutar_predicciones(user: Usuario = Depends(require_roles("GERENTE_RENTAS", "FISCALIZACION"))):
    try:
        result = run_predictions_batch()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=predictions_unavailable_reason()) from exc
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {**result, "muestra": []}
