# -*- coding: utf-8 -*-
"""Orquestador ETL - Sistema MDNI (Actividad 10)."""
from pathlib import Path

import pandas as pd

from .config import DEFAULT_INPUT, DEFAULT_OUTPUT, OFFICIAL_IDS
from .extract import build_metadata, read_excel, validate_schema
from .load import export_clean_data, save_report
from .transform import clean_contribuyentes, clean_deuda, flag_tiene_deuda, validate_fk


def _load_official_ids(path: Path) -> set[int]:
    if not Path(path).exists():
        return set()
    df = pd.read_excel(path, sheet_name="contribuyentes")
    return set(df["id"].astype(int))


def run_etl(
    input_path: Path | str = DEFAULT_INPUT,
    output_dir: Path | str = DEFAULT_OUTPUT,
    usuario: str = "equipo_rsu",
    official_ids_path: Path | str = OFFICIAL_IDS,
) -> dict:
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    official_ids = set()
    try:
        if Path(official_ids_path).exists():
            official_ids = _load_official_ids(official_ids_path)
    except Exception:
        official_ids = set()

    report = {"estado": "INICIADO", "warnings": []}

    # EXTRACT
    df_c_raw, df_d_raw = read_excel(input_path)
    report["metadata"] = build_metadata(input_path, usuario, df_c_raw, df_d_raw)
    report["warnings"] += validate_schema(df_c_raw, df_d_raw)

    # TRANSFORM
    df_c, stats_c = clean_contribuyentes(df_c_raw, official_ids)
    df_d, stats_d = clean_deuda(df_d_raw)
    df_c = flag_tiene_deuda(df_c, df_d)
    df_d, fk_removed = validate_fk(df_c, df_d)

    sin_deuda = int((~df_c["tiene_deuda"]).sum())
    pendiente_no_moroso = int(
        ((df_d["estado_pago"] == "PENDIENTE") & (df_d["es_moroso"] == "NO")).sum()
    )

    report["transform_contribuyentes"] = stats_c
    report["transform_deuda"] = stats_d
    report["calidad_post_etl"] = {
        "contribuyentes_salida": len(df_c),
        "deuda_salida": len(df_d),
        "contribuyentes_sin_deuda": sin_deuda,
        "filas_deuda_huerfanas_eliminadas": fk_removed,
        "inconsistencias_pendiente_no_moroso": pendiente_no_moroso,
        "tasa_morosidad_pct": round(float((df_d["es_moroso"] == "SI").mean() * 100), 2) if len(df_d) else 0,
    }

    # LOAD (export - PostgreSQL en Act. 12)
    data_path = export_clean_data(df_c, df_d, output_dir)
    report["load"] = {"archivo_salida": str(data_path), "destino_bd": "Pendiente Actividad 12"}

    report["estado"] = "COMPLETADO" if pendiente_no_moroso == 0 else "COMPLETADO_CON_AVISOS"
    if pendiente_no_moroso > 0:
        report["warnings"].append(f"Quedan {pendiente_no_moroso} PENDIENTE con es_moroso=NO")

    json_path, xlsx_path = save_report(report, output_dir)
    report["reporte_json"] = str(json_path)
    report["reporte_xlsx"] = str(xlsx_path)

    return report


if __name__ == "__main__":
    result = run_etl()
    print("ETL completado:", result["estado"])
    print("Salida:", result["load"]["archivo_salida"])
