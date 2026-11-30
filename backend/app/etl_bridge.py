# -*- coding: utf-8 -*-
"""Bridge to embedded ETL pipeline."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Any

import pandas as pd

from app.config import BASE_DIR, ETL_OUTPUT_DIR, FALLBACK_XLSX
from app.database import invalidate_xlsx_cache, load_etl_dataframes, log_carga, use_database
from app.services.predictions import predictions_unavailable_reason, run_predictions_batch

_ETL = BASE_DIR / "etl"
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


def _sync_fallback_xlsx(output_path: Path) -> None:
    FALLBACK_XLSX.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(output_path, FALLBACK_XLSX)
    invalidate_xlsx_cache()


def _post_etl_actions(output_path: Path, report: dict[str, Any], nombre_archivo: str) -> None:
    """Tras el ETL: sincroniza datos, carga a BD y ejecuta predicciones automáticamente."""
    _sync_fallback_xlsx(output_path)

    df_c = pd.read_excel(output_path, sheet_name="contribuyentes")
    df_d = pd.read_excel(output_path, sheet_name="deuda_tributaria")
    calidad = report.get("calidad_post_etl") or {}
    warnings_count = len(report.get("warnings") or [])
    estado = report.get("estado") or "COMPLETADO"
    carga_estado = "COMPLETADO"

    if use_database():
        try:
            report["carga_bd"] = load_etl_dataframes(df_c, df_d)
        except Exception as exc:
            carga_estado = "FALLIDO"
            report["carga_bd"] = {"estado": "ERROR", "detalle": str(exc)}
    else:
        report["carga_bd"] = {
            "estado": "OMITIDO",
            "detalle": "PostgreSQL no disponible; datos guardados en Excel de respaldo.",
        }

    if carga_estado == "FALLIDO":
        report["predicciones"] = {
            "estado": "OMITIDO",
            "detalle": "No se recalcularon predicciones porque la base de datos no se actualizó.",
        }
    else:
        try:
            report["predicciones"] = run_predictions_batch()
        except FileNotFoundError:
            report["predicciones"] = {"estado": "ERROR", "detalle": predictions_unavailable_reason()}
        except Exception as exc:
            report["predicciones"] = {"estado": "ERROR", "detalle": str(exc)}

    pred_ok = (report.get("predicciones") or {}).get("estado") != "ERROR"
    if carga_estado == "FALLIDO":
        log_estado = "FALLIDO"
    elif pred_ok:
        log_estado = "COMPLETADO" if estado.startswith("COMPLETADO") else "PARCIAL"
    else:
        log_estado = "PARCIAL"

    report["historial_carga"] = log_carga(
        nombre_archivo=nombre_archivo,
        usuario=report.get("metadata", {}).get("usuario") or "api_upload",
        filas_contrib=int(calidad.get("contribuyentes_salida") or len(df_c)),
        filas_deuda=int(calidad.get("deuda_salida") or len(df_d)),
        filas_ok=int(calidad.get("contribuyentes_salida") or 0) + int(calidad.get("deuda_salida") or 0),
        filas_error=int(calidad.get("filas_deuda_huerfanas_eliminadas") or 0),
        warnings=warnings_count,
        estado=log_estado,
        mensaje=f"ETL {estado}; predicciones: {(report.get('predicciones') or {}).get('estado', 'N/A')}",
    )


def run_etl_from_upload(
    input_path: Path | str,
    usuario: str = "api_upload",
    nombre_archivo: str = "carga.xlsx",
) -> dict[str, Any]:
    from etl.pipeline import run_etl

    ETL_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    result = run_etl(
        input_path=input_path,
        output_dir=ETL_OUTPUT_DIR,
        usuario=usuario,
        official_ids_path=Path("__omitir_muestra_oficial__"),
    )

    output_path = Path(result["load"]["archivo_salida"])
    if output_path.exists():
        _post_etl_actions(output_path, result, nombre_archivo)
    else:
        result["carga_bd"] = {"estado": "ERROR", "detalle": "No se generó archivo limpio del ETL."}
        result["predicciones"] = {"estado": "OMITIDO", "detalle": "ETL incompleto."}
        result["historial_carga"] = log_carga(
            nombre_archivo=nombre_archivo,
            usuario=usuario,
            filas_contrib=0,
            filas_deuda=0,
            estado="FALLIDO",
            mensaje="ETL incompleto — sin archivo de salida.",
        )

    return result
