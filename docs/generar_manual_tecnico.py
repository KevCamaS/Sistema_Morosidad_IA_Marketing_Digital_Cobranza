# -*- coding: utf-8 -*-
"""Genera Manual Técnico MDNI — Act. 27 / entregable VII."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = Path(__file__).resolve().parent
OUT_DOCX = BASE / "02_Manual_Tecnico_MDNI.docx"
OUT_PDF = BASE / "02_Manual_Tecnico_MDNI.pdf"


def shade(cell, color="D9E2F3"):
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(el)


def title(doc, text, level=0):
    if level == 0:
        p = doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(16)
        r.font.color.rgb = RGBColor(0x1B, 0x28, 0x38)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        doc.add_heading(text, level=level)


def add_table(doc, headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        t.rows[0].cells[i].text = h
        shade(t.rows[0].cells[i])
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    doc.add_paragraph()


def build_manual():
    doc = Document()
    title(doc, "MANUAL TÉCNICO")
    title(doc, "Sistema de Predicción de Morosidad Tributaria — MDNI")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Municipalidad Distrital de Nuevo Imperial · 2026").italic = True
    doc.add_paragraph()

    title(doc, "1. Arquitectura del sistema", 1)
    doc.add_paragraph(
        "Arquitectura full-stack de tres capas desplegada en producción con hosting gratuito:"
    )
    add_table(
        doc,
        ["Capa", "Tecnología", "URL / ubicación"],
        [
            ("Frontend", "React 18 + Vite + Tailwind CSS + ECharts", "https://mdni-sistema-morosidad.vercel.app"),
            ("Backend API", "FastAPI + Uvicorn + SQLAlchemy", "https://mdni-api.onrender.com"),
            ("Base de datos", "PostgreSQL 15 (schema mdni)", "Render — mdni-db"),
            ("ML", "Scikit-learn (.pkl serializado)", "backend/models/modelo_seleccionado.pkl"),
            ("ETL", "Python + Pandas + openpyxl", "backend/etl/"),
        ],
    )

    title(doc, "2. Diagrama lógico de componentes", 1)
    for item in [
        "Login JWT → roles municipales (GERENTE_RENTAS, FISCALIZACION, RECAUDACION, COACTIVO).",
        "Carga Excel → ETL → PostgreSQL → predicciones ML automáticas.",
        "Dashboard KPIs con filtros por zona y tipo de contribuyente.",
        "Exportación de predicciones en PDF, Excel y CSV.",
        "Historial de cargas y historial de accesos auditables.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    title(doc, "3. Modelo de datos (schema mdni)", 1)
    add_table(
        doc,
        ["Tabla", "Descripción"],
        [
            ("contribuyentes", "Padrón tributario: DNI/RUC, zona, tipo, predio, autoavalúo"),
            ("deuda_tributaria", "Obligaciones: impuesto, arbitrios, deuda, es_moroso, fecha_pago"),
            ("predicciones_morosidad", "Salida ML: probabilidad, nivel_riesgo, modelo_version"),
            ("usuarios", "Cuentas del sistema con rol y hash bcrypt"),
            ("historial_accesos", "Auditoría de login/logout/intentos fallidos"),
            ("historial_cargas", "Auditoría de importaciones Excel (RF-06)"),
        ],
    )

    title(doc, "4. Endpoints REST principales", 1)
    add_table(
        doc,
        ["Método", "Ruta", "Descripción"],
        [
            ("POST", "/api/auth/login", "Autenticación JWT"),
            ("GET", "/api/dashboard/kpis", "KPIs con filtros zona/tipo"),
            ("GET", "/api/predicciones", "Listado paginado de predicciones"),
            ("GET", "/api/predicciones/resumen", "Resumen distribución y top alto riesgo"),
            ("GET", "/api/predicciones/export/pdf", "Informe PDF de predicciones"),
            ("GET", "/api/predicciones/export/xlsx", "Exportación Excel"),
            ("GET", "/api/predicciones/export/csv", "Exportación CSV"),
            ("POST", "/api/predicciones/ejecutar", "Recalcular modelo ML"),
            ("POST", "/api/upload", "Carga Excel + ETL (Gerente)"),
            ("GET", "/api/cargas/historial", "Historial de cargas Excel"),
            ("GET", "/api/contribuyentes", "Padrón paginado"),
            ("GET/POST/PATCH/DELETE", "/api/usuarios/*", "Gestión de usuarios (Gerente)"),
            ("GET", "/api/health", "Estado del servicio"),
        ],
    )

    title(doc, "5. Instalación local", 1)
    doc.add_paragraph("Requisitos: Python 3.11+, Node.js 18+, PostgreSQL opcional.")
    for step in [
        "cd sistema/backend && pip install -r requirements.txt",
        "python scripts/seed_users.py",
        "python main.py  →  http://localhost:8000",
        "cd sistema/frontend && npm install && npm run dev  →  http://localhost:5173",
        "Variable VITE_API_URL=http://localhost:8000 en frontend/.env",
    ]:
        doc.add_paragraph(step, style="List Number")

    title(doc, "6. Despliegue en producción", 1)
    doc.add_paragraph("Ver DEPLOY_HOSTING.md en el repositorio. Resumen:")
    for item in [
        "Render: mdni-api + mdni-db desde render.yaml",
        "Vercel: frontend con VITE_API_URL=https://mdni-api.onrender.com",
        "ALLOWED_ORIGINS en Render incluye URL de Vercel",
        "Ejecutar scripts SQL Act. 9, 12 y seed_users.py",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    title(doc, "7. Mantenimiento y actualización", 1)
    for item in [
        "Reentrenar modelo: reemplazar backend/models/modelo_seleccionado.pkl",
        "Rotar SECRET_KEY y contraseñas de BD periódicamente en Render",
        "Plan Free Render: servicio duerme tras 15 min; primer acceso ~30 s",
        "Backup: exportar PostgreSQL desde Render o pgAdmin",
        "Logs ETL: backend/data/salida/log_ejecucion_etl.json",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    title(doc, "8. Seguridad", 1)
    for item in [
        "JWT con expiración configurable (JWT_EXPIRE_MINUTES)",
        "Contraseñas bcrypt; roles enforced en cada endpoint",
        "CORS restringido por ALLOWED_ORIGINS",
        "Historial de accesos con IP y evento",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_paragraph()
    p = doc.add_paragraph("— Fin del manual técnico —")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.save(OUT_DOCX)
    print(f"Word: {OUT_DOCX}")


def to_pdf():
    try:
        from docx2pdf import convert
        convert(str(OUT_DOCX), str(OUT_PDF))
        print(f"PDF: {OUT_PDF}")
    except Exception as exc:
        print(f"PDF no generado automáticamente: {exc}")


if __name__ == "__main__":
    BASE.mkdir(parents=True, exist_ok=True)
    build_manual()
    to_pdf()
