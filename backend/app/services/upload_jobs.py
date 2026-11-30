# -*- coding: utf-8 -*-
"""Carga Excel en segundo plano — archivos grandes no deben cortar el HTTP de Render."""
from __future__ import annotations

import threading
from datetime import datetime
from pathlib import Path
from typing import Any

from app.etl_bridge import run_etl_from_upload

_lock = threading.Lock()
_job: dict[str, Any] = {
    "estado": "IDLE",
    "mensaje": "",
    "archivo": None,
    "error": None,
    "report": None,
    "started_at": None,
    "finished_at": None,
}


def get_job() -> dict[str, Any]:
    with _lock:
        data = dict(_job)
    report = data.get("report") or {}
    return {
        "estado": data["estado"],
        "mensaje": data["mensaje"],
        "archivo": data["archivo"],
        "error": data["error"],
        "started_at": data["started_at"],
        "finished_at": data["finished_at"],
        "calidad_post_etl": report.get("calidad_post_etl"),
        "carga_bd": report.get("carga_bd"),
        "predicciones": report.get("predicciones"),
        "warnings": report.get("warnings", []),
        "archivo_original": data["archivo"],
        "archivo_procesado": (report.get("load") or {}).get("archivo_salida"),
    }


def is_busy() -> bool:
    with _lock:
        return _job["estado"] == "EN_PROCESO"


def start_upload_job(path: Path, usuario: str, nombre_archivo: str) -> dict[str, Any]:
    with _lock:
        if _job["estado"] == "EN_PROCESO":
            return {"ok": False, "detalle": "Ya hay una carga en proceso. Espere a que termine."}
        _job.update(
            {
                "estado": "EN_PROCESO",
                "mensaje": "Procesando ETL, base de datos y predicciones. Puede tardar 1–3 minutos en archivos grandes.",
                "archivo": nombre_archivo,
                "error": None,
                "report": None,
                "started_at": datetime.utcnow().isoformat(),
                "finished_at": None,
            }
        )
    threading.Thread(
        target=_run,
        args=(path, usuario, nombre_archivo),
        daemon=True,
        name="mdni-upload-etl",
    ).start()
    return {"ok": True}


def _run(path: Path, usuario: str, nombre_archivo: str) -> None:
    try:
        report = run_etl_from_upload(path, usuario=usuario, nombre_archivo=nombre_archivo)
        with _lock:
            _job.update(
                {
                    "estado": "COMPLETADO",
                    "mensaje": "Carga completada",
                    "report": report,
                    "error": None,
                    "finished_at": datetime.utcnow().isoformat(),
                }
            )
    except Exception as exc:
        with _lock:
            _job.update(
                {
                    "estado": "ERROR",
                    "mensaje": "Error al procesar el archivo",
                    "error": str(exc),
                    "report": None,
                    "finished_at": datetime.utcnow().isoformat(),
                }
            )
