# -*- coding: utf-8 -*-
"""Fase LOAD - Actividad 10. Exporta a Excel; PostgreSQL en Actividad 12."""
import json
from pathlib import Path

import pandas as pd


def export_clean_data(df_c: pd.DataFrame, df_d: pd.DataFrame, output_dir: Path) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "datos_limpios_post_etl.xlsx"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df_c.to_excel(writer, sheet_name="contribuyentes", index=False)
        df_d.to_excel(writer, sheet_name="deuda_tributaria", index=False)
    return path


def save_report(report: dict, output_dir: Path) -> tuple[Path, Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "log_ejecucion_etl.json"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    rows = []
    for section, data in report.items():
        if isinstance(data, dict):
            for k, v in data.items():
                rows.append([section, k, v])
        else:
            rows.append(["general", section, data])

    xlsx_path = output_dir / "reporte_ejecucion_etl.xlsx"
    pd.DataFrame(rows, columns=["Seccion", "Metrica", "Valor"]).to_excel(xlsx_path, index=False)
    return json_path, xlsx_path
