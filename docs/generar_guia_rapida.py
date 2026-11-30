# -*- coding: utf-8 -*-
"""
Guías de uso rápido MDNI — UNA por perfil (Login → módulos → Cerrar sesión).
Actividad 28: entrega física al personal municipal.
"""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = Path(__file__).resolve().parent
URL = "https://mdni-sistema-morosidad.vercel.app"
NAVY = RGBColor(0x1B, 0x28, 0x38)
CELESTE = RGBColor(0x00, 0x6B, 0x9A)

PROFILES = [
    {
        "file": "01_Guia_Rapida_Gerente_Rentas",
        "title": "Gerente del Área de Rentas",
        "user": "gerente.rentas",
        "password": "Rentas2026!",
        "modules": "Dashboard · Predicciones · Cargar datos · Contribuyentes · Administración",
        "steps": [
            ("1. Login", [
                f"Abra {URL} en Chrome o Edge.",
                "Usuario: gerente.rentas  |  Contraseña: Rentas2026!",
                "Pulse Ingresar. Espere si la primera carga del día tarda ~30 s.",
                "Verá 5 opciones en el menú izquierdo (acceso total).",
            ]),
            ("2. Dashboard", [
                "Revise KPIs: contribuyentes, tasa de morosidad %, deudas y al día.",
                "Filtre por zona y/o tipo de contribuyente; limpie filtros al terminar.",
                "Revise gráficos: zona, tipo, tendencia mensual y estado de pago.",
            ]),
            ("3. Predicciones", [
                "Consulte tarjetas Alto/Medio/Bajo, mapa de calor y top prioridad.",
                "Busque por nombre, DNI o zona; filtre por riesgo.",
                "Exporte informe: PDF (archivo), Excel o CSV.",
                "Opcional: Recalcular modelo tras actualizar datos.",
            ]),
            ("4. Cargar datos", [
                "Solo este perfil. Arrastre Excel .xlsx (formato ETL, máx. 10 MB).",
                "Espere resumen ETL + carga BD + predicciones automáticas.",
                "Respalde el archivo antes de cada carga.",
            ]),
            ("5. Contribuyentes", [
                "Consulte el padrón con búsqueda y paginación.",
                "Verifique DNI/RUC, zona, tipo y si tiene deuda.",
            ]),
            ("6. Administración", [
                "Usuarios: crear, activar/desactivar o eliminar cuentas (no la del Gerente).",
                "Historial de cargas: cada importación Excel con estado y filas.",
                "Historial de accesos: entradas, salidas e intentos fallidos.",
            ]),
            ("7. Cerrar sesión", [
                "Al final de la barra lateral pulse Cerrar sesión.",
                "Confirme que vuelve a la pantalla de login.",
                "No deje la sesión abierta en PCs compartidas.",
            ]),
        ],
    },
    {
        "file": "02_Guia_Rapida_Fiscalizacion",
        "title": "Subgerente de Fiscalización",
        "user": "fiscalizacion",
        "password": "Fiscal2026!",
        "modules": "Dashboard · Predicciones · Contribuyentes",
        "steps": [
            ("1. Login", [
                f"Abra {URL}.",
                "Usuario: fiscalizacion  |  Contraseña: Fiscal2026!",
                "Pulse Ingresar. En el menú verá solo 3 módulos (sin Cargar datos ni Administración).",
            ]),
            ("2. Dashboard", [
                "Revise tasa de morosidad y zonas con mayor problema.",
                "Use filtros zona/tipo para priorizar territorio a fiscalizar.",
                "Compare gráficos de zona, tipo y tendencia mensual.",
            ]),
            ("3. Predicciones (su módulo clave)", [
                "Revise distribución Alto / Medio / Bajo.",
                "En Prioridad máxima anote los 3–5 casos de mayor probabilidad.",
                "Filtre por Alto; busque por zona o DNI.",
                "Exporte PDF o Excel para su reporte de fiscalización.",
                "Puede Recalcular modelo si el Gerente actualizó datos.",
            ]),
            ("4. Contribuyentes", [
                "Cruce casos de alto riesgo con el padrón (nombre, DNI, zona).",
                "Confirme datos antes de programar visita o notificación.",
            ]),
            ("5. Cerrar sesión", [
                "Pulse Cerrar sesión al final de la barra lateral.",
                "Verifique que vuelve al login.",
            ]),
        ],
    },
    {
        "file": "03_Guia_Rapida_Recaudacion",
        "title": "Subgerente de Recaudación",
        "user": "recaudacion",
        "password": "Recaud2026!",
        "modules": "Dashboard · Contribuyentes",
        "steps": [
            ("1. Login", [
                f"Abra {URL}.",
                "Usuario: recaudacion  |  Contraseña: Recaud2026!",
                "Pulse Ingresar. Solo verá Dashboard y Contribuyentes (sin Predicciones).",
            ]),
            ("2. Dashboard (enfoque cobranza)", [
                "Priorice KPIs: registros al día vs morosos y tasa de morosidad %.",
                "Revise gráfico Estado de pago (al día / moroso).",
                "Filtre por zona para campañas de cobranza amigable.",
                "Use tendencia mensual para ver evolución reciente.",
            ]),
            ("3. Contribuyentes", [
                "Busque por DNI/RUC para atención en ventanilla.",
                "Revise zona, tipo y si el registro tiene deuda.",
                "Navegue páginas con Anterior / Siguiente.",
            ]),
            ("4. Si necesita predicciones ML", [
                "Este perfil no ve Predicciones.",
                "Solicite al Gerente o Fiscalización el PDF/Excel exportado.",
            ]),
            ("5. Cerrar sesión", [
                "Pulse Cerrar sesión en la barra lateral.",
                "Confirme retorno a la pantalla de login.",
            ]),
        ],
    },
    {
        "file": "04_Guia_Rapida_Coactivo",
        "title": "Subgerente de Coactivo",
        "user": "coactivo",
        "password": "Coactivo2026!",
        "modules": "Dashboard (zonas críticas) · Predicciones (solo riesgo ALTO)",
        "steps": [
            ("1. Login", [
                f"Abra {URL}.",
                "Usuario: coactivo  |  Contraseña: Coactivo2026!",
                "Pulse Ingresar. Leerá un aviso: vista priorizada para cobranza coactiva.",
            ]),
            ("2. Dashboard", [
                "Solo zonas con tasa de morosidad ≥ 50%.",
                "Si una zona no aparece, no alcanza el umbral de criticidad.",
                "Revise KPIs y gráficos bajo ese enfoque.",
            ]),
            ("3. Predicciones (solo ALTO)", [
                "El sistema muestra únicamente riesgo Alto (no Medio/Bajo).",
                "Ordene por probabilidad (%) y deuda (S/).",
                "Busque por zona o DNI un caso específico.",
                "Exporte PDF/Excel del listado Alto para expediente coactivo.",
            ]),
            ("4. Lo que NO verá (es normal)", [
                "No tiene Cargar datos, Contribuyentes ni Administración.",
                "No puede crear usuarios ni importar Excel.",
            ]),
            ("5. Cerrar sesión", [
                "Pulse Cerrar sesión al terminar.",
                "No deje la sesión abierta en equipos compartidos.",
            ]),
        ],
    },
]


def shade(cell, color="E8F4F8"):
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(el)


def build_one(profile: dict) -> Path:
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(1.2)
        s.bottom_margin = Cm(1.2)
        s.left_margin = Cm(1.6)
        s.right_margin = Cm(1.6)

    p = doc.add_paragraph()
    r = p.add_run("GUÍA DE USO RÁPIDO — MDNI")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = NAVY
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p2 = doc.add_paragraph()
    r2 = p2.add_run(profile["title"])
    r2.bold = True
    r2.font.size = Pt(13)
    r2.font.color.rgb = CELESTE
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rs = sub.add_run("Municipalidad Distrital de Nuevo Imperial · Área de Rentas · Capacitación final 2026")
    rs.italic = True
    rs.font.size = Pt(9)

    # Credenciales box
    t = doc.add_table(rows=3, cols=2)
    t.style = "Table Grid"
    data = [
        ("URL del sistema", URL),
        ("Usuario / Contraseña", f"{profile['user']}  /  {profile['password']}"),
        ("Módulos visibles", profile["modules"]),
    ]
    for i, (a, b) in enumerate(data):
        t.rows[i].cells[0].text = a
        t.rows[i].cells[1].text = b
        shade(t.rows[i].cells[0])
        for cell in t.rows[i].cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(9)
                    if cell == t.rows[i].cells[0]:
                        run.bold = True

    doc.add_paragraph()

    for title, items in profile["steps"]:
        hp = doc.add_paragraph()
        hr = hp.add_run(title)
        hr.bold = True
        hr.font.size = Pt(11)
        hr.font.color.rgb = NAVY
        for item in items:
            bp = doc.add_paragraph(item, style="List Bullet")
            for run in bp.runs:
                run.font.size = Pt(9)

    foot = doc.add_paragraph()
    fr = foot.add_run(
        "Soporte: Gerente del Área de Rentas. Manual completo: 01_Manual_Usuario_MDNI.pdf. "
        "Cierre siempre la sesión al terminar."
    )
    fr.italic = True
    fr.font.size = Pt(8)

    out = BASE / f"{profile['file']}.docx"
    doc.save(out)
    print(f"Word: {out}")
    return out


def to_pdf(docx_path: Path):
    pdf_path = docx_path.with_suffix(".pdf")
    try:
        from docx2pdf import convert
        convert(str(docx_path), str(pdf_path))
        print(f"PDF: {pdf_path}")
        return
    except Exception:
        pass
    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        d = word.Documents.Open(str(docx_path.resolve()))
        d.SaveAs(str(pdf_path.resolve()), FileFormat=17)
        d.Close()
        word.Quit()
        print(f"PDF: {pdf_path}")
    except Exception as exc:
        print(f"PDF pendiente para {docx_path.name}: {exc}")


def build_index():
    """Hoja índice / portada del paquete de guías."""
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(2)
        s.bottom_margin = Cm(2)
        s.left_margin = Cm(2)
        s.right_margin = Cm(2)

    p = doc.add_paragraph()
    r = p.add_run("PAQUETE DE GUÍAS RÁPIDAS POR PERFIL")
    r.bold = True
    r.font.size = Pt(16)
    r.font.color.rgb = NAVY
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.add_run("Sistema de predicción de morosidad tributaria — MDNI").italic = True

    doc.add_paragraph()
    para = doc.add_paragraph(
        "Entregue a cada beneficiario SOLO la guía de su perfil. "
        "Cada guía detalla el flujo desde el Login hasta Cerrar sesión, "
        "con los módulos que realmente ve ese usuario."
    )
    for run in para.runs:
        run.font.size = Pt(11)

    t = doc.add_table(rows=1, cols=3)
    t.style = "Table Grid"
    headers = ["Perfil", "Archivo PDF", "Usuario"]
    for i, h in enumerate(headers):
        t.rows[0].cells[i].text = h
        shade(t.rows[0].cells[i], "1B2838")
        for para in t.rows[0].cells[i].paragraphs:
            for run in para.runs:
                run.bold = True
                run.font.size = Pt(10)
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for pr in PROFILES:
        row = t.add_row().cells
        row[0].text = pr["title"]
        row[1].text = f"{pr['file']}.pdf"
        row[2].text = pr["user"]

    doc.add_paragraph()
    tip = doc.add_paragraph()
    tip.add_run(f"URL producción: {URL}").bold = True
    tip2 = doc.add_paragraph("Complemento: Manual de Usuario completo (01_Manual_Usuario_MDNI.pdf).")

    out = BASE / "03_Guia_Uso_Rapido_MDNI.docx"
    doc.save(out)
    print(f"Índice: {out}")
    to_pdf(out)


if __name__ == "__main__":
    BASE.mkdir(parents=True, exist_ok=True)
    build_index()
    for pr in PROFILES:
        path = build_one(pr)
        to_pdf(path)
