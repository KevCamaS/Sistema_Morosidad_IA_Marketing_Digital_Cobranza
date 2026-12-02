# -*- coding: utf-8 -*-
"""Load ML model and run morosidad predictions."""
from __future__ import annotations

import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from app.config import MODEL_PATH

FEATURES_CAT = ["tipo_contribuyente", "tipo_predio", "zona", "origen_datos", "estado_pago"]
FEATURES_NUM = [
    "valor_autoavaluo",
    "n_predios",
    "impuesto_predial",
    "arbitrios",
    "total_obligacion",
    "monto_pagado",
    "deuda_pendiente",
    "interes_mora",
    "deuda_total",
    "n_notificaciones",
]

_model_cache: dict[str, Any] | None = None


def _risk_level(prob: float) -> str:
    if prob >= 0.65:
        return "ALTO"
    if prob >= 0.35:
        return "MEDIO"
    return "BAJO"


def load_model(model_path: Path | str | None = None) -> dict[str, Any]:
    global _model_cache
    path = Path(model_path or MODEL_PATH)
    if _model_cache is not None and _model_cache.get("_path") == str(path):
        return _model_cache
    if not path.exists():
        raise FileNotFoundError(f"Modelo no encontrado: {path}")
    with open(path, "rb") as fh:
        data = pickle.load(fh)
    data["_path"] = str(path)
    _model_cache = data
    return data


def build_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in FEATURES_CAT:
        if col in out.columns:
            out[col] = out[col].fillna("NO DEFINIDO").astype(str).str.strip().str.upper()
    for col in FEATURES_NUM:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce").fillna(0)
    out["ratio_pago"] = np.where(
        out["total_obligacion"] > 0,
        out["monto_pagado"] / out["total_obligacion"],
        0,
    )
    out["deuda_por_predio"] = np.where(
        out["n_predios"] > 0,
        out["deuda_total"] / out["n_predios"],
        out["deuda_total"],
    )
    return out


def predict_batch(df: pd.DataFrame, model_path: Path | str | None = None) -> list[dict[str, Any]]:
    model_data = load_model(model_path)
    pipeline = model_data["pipeline"]
    features = model_data.get("features")

    feat_df = build_feature_frame(df)
    if "contribuyente_id" not in feat_df.columns:
        raise ValueError("Se requiere columna contribuyente_id")

    if features:
        missing = [f for f in features if f not in feat_df.columns]
        for col in missing:
            feat_df[col] = 0 if col in ("ratio_pago", "deuda_por_predio") else "NO DEFINIDO"
        X = feat_df[features]
    else:
        drop_cols = {"contribuyente_id", "es_moroso"}
        X = feat_df.drop(columns=[c for c in drop_cols if c in feat_df.columns])

    probas = pipeline.predict_proba(X)[:, 1]
    model_name = model_data.get("model_name", Path(model_data["_path"]).stem)

    results: list[dict[str, Any]] = []
    for idx, prob in enumerate(probas):
        p = round(float(prob), 4)
        row = feat_df.iloc[idx]
        item: dict[str, Any] = {
            "contribuyente_id": int(row["contribuyente_id"]),
            "probabilidad": p,
            "nivel_riesgo": _risk_level(p),
            "modelo_version": model_name,
        }
        # Enrich for demo/API without PostgreSQL join
        for src, dst in (
            ("nombre_contribuyente", "nombre_contribuyente"),
            ("dni_ruc", "dni_ruc"),
            ("zona", "zona"),
            ("deuda_total", "deuda_total"),
        ):
            if src in feat_df.columns and pd.notna(row.get(src)):
                item[dst] = row[src]
        results.append(item)
    return results
