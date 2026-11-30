# -*- coding: utf-8 -*-
"""Ejecución batch del modelo de morosidad."""
from __future__ import annotations

from app.config import MODEL_PATH
from app.database import (
    count_predicciones,
    fetch_merged_features,
    fetch_predicciones_resumen,
    has_ml_source_data,
    save_predictions,
)
from app.ml.predictor import load_model, predict_batch


def run_predictions_batch() -> dict:
    """Ejecuta el modelo ML sobre los datos actuales y guarda las predicciones."""
    load_model()
    df = fetch_merged_features()
    if df.empty:
        raise ValueError("No hay datos para predecir")

    predictions = predict_batch(df)
    model_name = predictions[0]["modelo_version"] if predictions else "desconocido"
    saved = save_predictions(predictions, model_name)

    alto = sum(1 for p in saved if p["nivel_riesgo"] == "ALTO")
    medio = sum(1 for p in saved if p["nivel_riesgo"] == "MEDIO")
    bajo = sum(1 for p in saved if p["nivel_riesgo"] == "BAJO")

    return {
        "estado": "COMPLETADO",
        "total_predicciones": len(saved),
        "modelo": model_name,
        "distribucion_riesgo": {"ALTO": alto, "MEDIO": medio, "BAJO": bajo},
    }


def predictions_unavailable_reason() -> str:
    return (
        f"Modelo ML no disponible en {MODEL_PATH}. "
        "Ejecute Actividad_14/entrenar_modelos.py primero."
    )


def ensure_predictions_if_needed() -> dict | None:
    """Genera predicciones si hay datos tributarios pero aún no existen resultados."""
    if not has_ml_source_data() or count_predicciones() > 0:
        return None
    try:
        return run_predictions_batch()
    except (FileNotFoundError, ValueError, OSError):
        return None
