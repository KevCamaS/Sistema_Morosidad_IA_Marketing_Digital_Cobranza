# -*- coding: utf-8 -*-
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
DATA = BACKEND / "data"

COLS_CONTRIB = [
    "id", "dni_ruc", "nombre_contribuyente", "tipo_contribuyente", "zona",
    "direccion", "tipo_predio", "valor_autoavaluo", "n_predios", "telefono",
]

COLS_DEUDA = [
    "id_reg", "id_contrib", "anio", "impuesto_predial", "arbitrios",
    "total_obligacion", "estado_pago", "monto_pagado", "deuda_pendiente",
    "interes_mora", "deuda_total", "fecha_pago", "n_notificaciones", "es_moroso",
]

COLS_DROP = ["anio_inscripcion", "email"]

DEFAULT_INPUT = DATA / "contribuyentes_ampliado_6000.xlsx"
OFFICIAL_IDS = DATA / "muestra_contribuyentes_oficial_1000.xlsx"
DEFAULT_OUTPUT = DATA / "salida"
