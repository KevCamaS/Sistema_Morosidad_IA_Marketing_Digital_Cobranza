# -*- coding: utf-8 -*-
"""Fase EXTRACT - Actividad 10."""
from datetime import datetime
from pathlib import Path

import pandas as pd

from .config import COLS_CONTRIB, COLS_DEUDA


class ExtractError(Exception):
    pass


def read_excel(path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    path = Path(path)
    if not path.exists():
        raise ExtractError(f"Archivo no encontrado: {path}")
    try:
        df_c = pd.read_excel(path, sheet_name="contribuyentes")
        df_d = pd.read_excel(path, sheet_name="deuda_2025")
    except Exception as exc:
        raise ExtractError(f"Error leyendo Excel: {exc}") from exc
    keep_c = [c for c in COLS_CONTRIB if c in df_c.columns]
    extra_c = [c for c in ("anio_inscripcion", "email") if c in df_c.columns]
    df_c = df_c[keep_c + extra_c]
    keep_d = [c for c in COLS_DEUDA if c in df_d.columns]
    df_d = df_d[keep_d]
    return df_c, df_d


def validate_schema(df_c: pd.DataFrame, df_d: pd.DataFrame) -> list[str]:
    warnings = []
    missing_c = [c for c in COLS_CONTRIB if c not in df_c.columns]
    missing_d = [c for c in COLS_DEUDA if c not in df_d.columns]
    if missing_c:
        raise ExtractError(f"Columnas faltantes en contribuyentes: {missing_c}")
    if missing_d:
        raise ExtractError(f"Columnas faltantes en deuda_2025: {missing_d}")
    if df_c.empty:
        raise ExtractError("Hoja contribuyentes vacia")
    if df_d.empty:
        warnings.append("Hoja deuda_2025 vacia")
    return warnings


def build_metadata(path: Path, usuario: str, df_c: pd.DataFrame, df_d: pd.DataFrame) -> dict:
    return {
        "nombre_archivo": Path(path).name,
        "fecha_carga": datetime.now().isoformat(timespec="seconds"),
        "usuario": usuario,
        "filas_contrib_entrada": len(df_c),
        "filas_deuda_entrada": len(df_d),
    }
