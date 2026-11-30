# -*- coding: utf-8 -*-
"""Fase TRANSFORM - Actividad 10."""
import re

import numpy as np
import pandas as pd

from .config import COLS_DROP


def _norm_text(val):
    if pd.isna(val):
        return val
    return str(val).strip().upper()


def _norm_tipo_contribuyente(val) -> str:
    """Normaliza variantes rotas (mojibake) a valores permitidos en PostgreSQL."""
    if pd.isna(val):
        return "NO DEFINIDO"
    s = str(val).strip().upper()
    if s in ("NATURAL", "JURIDICA", "NO DEFINIDO"):
        return s
    compact = re.sub(r"[^A-Z0-9 ]+", "", s)
    if compact.startswith("JUR") and "DICA" in compact:
        return "JURIDICA"
    if "NATURAL" in compact:
        return "NATURAL"
    if "NO DEFINIDO" in s or compact in ("", "NAN", "NONE"):
        return "NO DEFINIDO"
    return "NO DEFINIDO"


def _norm_tipo_predio(val) -> str:
    if pd.isna(val):
        return "NO DEFINIDO"
    s = str(val).strip().upper()
    if s in ("URBANO", "RUSTICO", "NO DEFINIDO"):
        return s
    compact = re.sub(r"[^A-Z0-9 ]+", "", s)
    if "URBANO" in compact:
        return "URBANO"
    if "RUSTICO" in compact or "RUST" in compact:
        return "RUSTICO"
    return "NO DEFINIDO"


def _norm_estado_pago(val) -> str:
    """Normaliza estado de pago a valores permitidos en PostgreSQL."""
    if pd.isna(val):
        return "PENDIENTE"
    s = str(val).strip().upper()
    allowed = {"PENDIENTE", "PAGO PARCIAL", "CANCELADO", "SIN OBLIGACION"}
    if s in allowed:
        return s
    compact = re.sub(r"[^A-Z0-9 ]+", "", s)
    if "SIN" in compact and "OBLIG" in compact:
        return "SIN OBLIGACION"
    if "PAGO" in compact and "PARCIAL" in compact:
        return "PAGO PARCIAL"
    if "CANCEL" in compact:
        return "CANCELADO"
    if "PEND" in compact:
        return "PENDIENTE"
    return "PENDIENTE"


def clean_contribuyentes(df: pd.DataFrame, official_ids: set[int]) -> tuple[pd.DataFrame, dict]:
    stats = {"duplicados_eliminados": 0, "nulos_dni": 0}
    out = df.copy()

    before = len(out)
    out = out.drop_duplicates(subset=["id"], keep="first")
    stats["duplicados_eliminados"] = before - len(out)

    for col in ["nombre_contribuyente", "tipo_contribuyente", "zona", "direccion", "tipo_predio"]:
        if col in out.columns:
            out[col] = out[col].apply(_norm_text)

    if "tipo_contribuyente" in out.columns:
        out["tipo_contribuyente"] = out["tipo_contribuyente"].apply(_norm_tipo_contribuyente)

    if "tipo_predio" in out.columns:
        out["tipo_predio"] = out["tipo_predio"].apply(_norm_tipo_predio)

    for col in COLS_DROP:
        if col in out.columns:
            out = out.drop(columns=[col])

    stats["nulos_dni"] = int(out["dni_ruc"].isna().sum())

    out["valor_autoavaluo"] = pd.to_numeric(out["valor_autoavaluo"], errors="coerce").fillna(0).clip(lower=0)
    out["n_predios"] = pd.to_numeric(out["n_predios"], errors="coerce").fillna(1).astype(int).clip(lower=1)

    if "telefono" in out.columns:
        out["telefono"] = out["telefono"].apply(_clean_phone)

    out["origen_datos"] = np.where(out["id"].isin(official_ids), "OFICIAL", "SINTETICO")

    ids_con_deuda = set()  # se completa en pipeline
    out["tiene_deuda"] = False

    keep = [
        "id", "dni_ruc", "nombre_contribuyente", "tipo_contribuyente", "zona",
        "direccion", "tipo_predio", "valor_autoavaluo", "n_predios", "telefono",
        "origen_datos", "tiene_deuda",
    ]
    return out[[c for c in keep if c in out.columns]], stats


def _clean_phone(val):
    if val is None or (isinstance(val, float) and not np.isfinite(val)) or pd.isna(val):
        return None
    try:
        if isinstance(val, float):
            val = str(int(val))
        digits = re.sub(r"\D", "", str(val))
        return digits[:15] if digits else None
    except (ValueError, OverflowError, TypeError):
        return None


def clean_deuda(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    stats = {"duplicados_eliminados": 0, "es_moroso_corregidos": 0, "outliers_recortados": 0}
    out = df.copy()

    before = len(out)
    out = out.drop_duplicates(subset=["id_reg"], keep="first")
    stats["duplicados_eliminados"] = before - len(out)

    out = out.rename(columns={"id_contrib": "contribuyente_id", "anio": "anio_tributario"})

    for col in ["estado_pago", "es_moroso"]:
        out[col] = out[col].apply(_norm_text)

    out["estado_pago"] = out["estado_pago"].apply(_norm_estado_pago)

    num_cols = [
        "impuesto_predial", "arbitrios", "total_obligacion", "monto_pagado",
        "deuda_pendiente", "interes_mora", "deuda_total", "n_notificaciones",
    ]
    for col in num_cols:
        out[col] = pd.to_numeric(out[col], errors="coerce").fillna(0).clip(lower=0)

    out["anio_tributario"] = pd.to_numeric(out["anio_tributario"], errors="coerce").fillna(2025).astype(int)
    out["fecha_pago"] = pd.to_datetime(out["fecha_pago"], errors="coerce")

    before_fix = out["es_moroso"].copy()
    out["es_moroso"] = out.apply(_calc_es_moroso, axis=1)
    stats["es_moroso_corregidos"] = int((before_fix != out["es_moroso"]).sum())

    p99 = out["deuda_total"].quantile(0.99)
    outliers = out["deuda_total"] > p99
    stats["outliers_recortados"] = int(outliers.sum())
    out.loc[outliers, "deuda_total"] = p99

    keep = [
        "id_reg", "contribuyente_id", "anio_tributario", "impuesto_predial", "arbitrios",
        "total_obligacion", "estado_pago", "monto_pagado", "deuda_pendiente",
        "interes_mora", "deuda_total", "fecha_pago", "n_notificaciones", "es_moroso",
    ]
    return out[keep], stats


def _calc_es_moroso(row) -> str:
    estado = row.get("estado_pago", "")
    deuda = float(row.get("deuda_pendiente", 0) or 0)
    if estado in ("CANCELADO", "SIN OBLIGACION"):
        return "NO"
    if estado in ("PENDIENTE", "PAGO PARCIAL") and deuda > 0:
        return "SI"
    if estado == "PAGO PARCIAL" and deuda <= 0:
        return "NO"
    return str(row.get("es_moroso", "NO")).upper()


def flag_tiene_deuda(df_c: pd.DataFrame, df_d: pd.DataFrame) -> pd.DataFrame:
    ids = set(df_d["contribuyente_id"].dropna().astype(int))
    out = df_c.copy()
    out["tiene_deuda"] = out["id"].isin(ids)
    return out


def validate_fk(df_c: pd.DataFrame, df_d: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    valid_ids = set(df_c["id"])
    mask = df_d["contribuyente_id"].isin(valid_ids)
    removed = int((~mask).sum())
    return df_d[mask].copy(), removed
