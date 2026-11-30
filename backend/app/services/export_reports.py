# -*- coding: utf-8 -*-
"""Exportación de reportes de predicciones — RF-13, RF-22."""
from __future__ import annotations

from datetime import datetime
from io import BytesIO
from typing import Any

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.database import fetch_predicciones_export, fetch_predicciones_resumen


def _rows_to_dataframe(rows: list[dict[str, Any]]) -> pd.DataFrame:
    data = []
    for r in rows:
        data.append(
            {
                "Contribuyente": r.get("contribuyente") or "",
                "DNI/RUC": r.get("dni_ruc") or "",
                "Zona": r.get("zona") or "",
                "Deuda (S/)": round(float(r.get("deuda_total") or 0), 2),
                "Probabilidad (%)": round(float(r.get("probabilidad") or 0) * 100, 1),
                "Nivel riesgo": r.get("nivel_riesgo") or "",
                "Modelo": r.get("modelo_version") or "",
                "Fecha predicción": r.get("fecha_prediccion") or "",
            }
        )
    return pd.DataFrame(data)


def export_predicciones_csv(nivel_riesgo: str | None = None, zona: str | None = None) -> bytes:
    rows = fetch_predicciones_export(nivel_riesgo=nivel_riesgo, zona=zona)
    df = _rows_to_dataframe(rows)
    return df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")


def export_predicciones_xlsx(nivel_riesgo: str | None = None, zona: str | None = None) -> bytes:
    rows = fetch_predicciones_export(nivel_riesgo=nivel_riesgo, zona=zona)
    resumen = fetch_predicciones_resumen()
    df = _rows_to_dataframe(rows)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Predicciones", index=False)
        resumen_rows = [
            ("Total predicciones", resumen.get("total", 0)),
            ("Riesgo ALTO", resumen.get("distribucion", {}).get("ALTO", 0)),
            ("Riesgo MEDIO", resumen.get("distribucion", {}).get("MEDIO", 0)),
            ("Riesgo BAJO", resumen.get("distribucion", {}).get("BAJO", 0)),
            ("Modelo", resumen.get("modelo") or "—"),
            ("Última ejecución", resumen.get("fecha_ultima") or "—"),
            ("Generado", datetime.now().strftime("%Y-%m-%d %H:%M")),
        ]
        pd.DataFrame(resumen_rows, columns=["Métrica", "Valor"]).to_excel(
            writer, sheet_name="Resumen", index=False
        )
    buffer.seek(0)
    return buffer.read()


def export_predicciones_pdf(
    nivel_riesgo: str | None = None,
    zona: str | None = None,
    generado_por: str = "Sistema MDNI",
) -> bytes:
    rows = fetch_predicciones_export(nivel_riesgo=nivel_riesgo, zona=zona)
    resumen = fetch_predicciones_resumen()
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=1.2 * cm,
        rightMargin=1.2 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "MdniTitle",
        parent=styles["Heading1"],
        fontSize=16,
        textColor=colors.HexColor("#1B2838"),
        spaceAfter=8,
    )
    sub_style = ParagraphStyle(
        "MdniSub",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=12,
    )

    dist = resumen.get("distribucion") or {}
    filtros = []
    if nivel_riesgo:
        filtros.append(f"Riesgo: {nivel_riesgo.upper()}")
    if zona:
        filtros.append(f"Zona: {zona}")
    filtro_txt = " · ".join(filtros) if filtros else "Todos los registros"

    story = [
        Paragraph("Informe de Predicciones de Morosidad Tributaria", title_style),
        Paragraph(
            f"Municipalidad Distrital de Nuevo Imperial · Área de Rentas<br/>"
            f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')} · Usuario: {generado_por}<br/>"
            f"Filtros: {filtro_txt} · Modelo: {resumen.get('modelo') or '—'}",
            sub_style,
        ),
        Paragraph(
            f"<b>Resumen:</b> {resumen.get('total', 0)} predicciones — "
            f"Alto: {dist.get('ALTO', 0)} | Medio: {dist.get('MEDIO', 0)} | Bajo: {dist.get('BAJO', 0)}",
            styles["Normal"],
        ),
        Spacer(1, 0.4 * cm),
    ]

    headers = ["Contribuyente", "DNI/RUC", "Zona", "Deuda S/", "Prob. %", "Riesgo"]
    table_data = [headers]
    for r in rows[:500]:
        table_data.append(
            [
                (r.get("contribuyente") or "")[:40],
                r.get("dni_ruc") or "—",
                (r.get("zona") or "—")[:22],
                f"{float(r.get('deuda_total') or 0):,.2f}",
                f"{float(r.get('probabilidad') or 0) * 100:.0f}%",
                r.get("nivel_riesgo") or "—",
            ]
        )

    if len(rows) > 500:
        story.append(
            Paragraph(
                f"Nota: se muestran 500 de {len(rows)} registros. Use Excel/CSV para el listado completo.",
                sub_style,
            )
        )

    col_widths = [7.5 * cm, 3 * cm, 4 * cm, 2.5 * cm, 2 * cm, 2 * cm]
    table = Table(table_data, colWidths=col_widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B2838")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(table)
    doc.build(story)
    buffer.seek(0)
    return buffer.read()
