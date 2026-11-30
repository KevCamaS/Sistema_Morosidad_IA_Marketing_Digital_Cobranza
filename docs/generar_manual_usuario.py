# -*- coding: utf-8 -*-
"""Genera Manual de Usuario MDNI en Word y PDF."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = Path(__file__).resolve().parent
OUT_DOCX = BASE / "01_Manual_Usuario_MDNI.docx"
OUT_PDF = BASE / "01_Manual_Usuario_MDNI.pdf"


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
    title(doc, "MANUAL DE USUARIO")
    title(doc, "Sistema de Morosidad Tributaria — Área de Rentas")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Municipalidad Distrital de Nuevo Imperial").italic = True
    doc.add_paragraph()

    title(doc, "I. Datos del proyecto RSU", 1)
    doc.add_paragraph("1.1. Facultad: Ingeniería")
    doc.add_paragraph("1.2. Escuela Profesional: Ingeniería de Sistemas")
    doc.add_paragraph("1.3. Asesor o Responsable: Dr. Edwin Roque Tito")
    doc.add_paragraph("1.4. Semestre: 2026 - I")
    doc.add_paragraph("1.5. Ciclo: IX")
    doc.add_paragraph("1.6. Tipo: Proyección Social (X)  Extensión ( )")
    doc.add_paragraph("1.7. Participantes: 4")
    doc.add_paragraph()
    doc.add_paragraph("1.7. Integrantes del equipo:", style="List Bullet")
    add_table(
        doc,
        ["N°", "Apellidos y Nombres", "Código Estudiante", "Ciclo"],
        [
            ("1", "Cama Sánchez, Kevin Anthony", "2201010044", "IX"),
            ("2", "Garay Torres, Angel Junior", "2201010137", "IX"),
            ("3", "Mendoza Huari, Ricardo Stewars", "2101080231", "IX"),
            ("4", "Yaranga Huamanchaqui, Oscar Andres", "2201010379", "IX"),
        ],
    )
    doc.add_paragraph("1.8. Población beneficiada:", style="List Bullet")
    add_table(
        doc,
        ["Entidad", "Cantidad de población beneficiada"],
        [("Pública (Municipalidad Distrital de Nuevo Imperial)", "4")],
    )
    doc.add_paragraph("1.9. Lugar de ejecución:", style="List Bullet")
    add_table(
        doc,
        ["Lugar de ejecución", "Distrito", "Provincia", "Región"],
        [("Jr. Manchego Muñoz N° 410", "Nuevo Imperial", "Cañete", "Lima")],
    )

    title(doc, "II. Introducción", 1)
    doc.add_paragraph(
        "Este manual orienta al personal del Área de Rentas de la Municipalidad Distrital de "
        "Nuevo Imperial en el uso del Sistema de Morosidad Tributaria. El sistema permite "
        "consultar indicadores, contribuyentes y predicciones según el perfil asignado a "
        "cada usuario."
    )

    title(doc, "III. Requisitos de acceso", 1)
    for item in [
        "Navegador web actualizado (Chrome, Edge o Firefox).",
        "Credenciales institucionales proporcionadas por el Área de Rentas.",
        "Conexión a la red institucional o URL oficial del sistema en producción.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    title(doc, "IV. Inicio de sesión y cierre", 1)
    doc.add_paragraph("1. Abra la dirección del sistema en su navegador.")
    doc.add_paragraph("2. Ingrese su usuario y contraseña en el formulario.")
    doc.add_paragraph("3. Presione «Ingresar».")
    doc.add_paragraph("4. Para salir, use «Cerrar sesión» en la barra lateral.")
    doc.add_paragraph(
        "Toda entrada, salida e intento fallido queda registrado con fines de seguridad."
    )

    title(doc, "V. Usuarios del sistema", 1)
    add_table(
        doc,
        ["Usuario", "Contraseña inicial", "Perfil"],
        [
            ("gerente.rentas", "Rentas2026!", "Gerente del Área de Rentas"),
            ("fiscalizacion", "Fiscal2026!", "Subgerente de Fiscalización"),
            ("recaudacion", "Recaud2026!", "Subgerente de Recaudación"),
            ("coactivo", "Coactivo2026!", "Subgerente de Coactivo"),
        ],
    )
    doc.add_paragraph(
        "Recomendación: cambiar las contraseñas iniciales al primer ingreso."
    )

    title(doc, "VI. Guía por perfil de usuario", 1)

    profiles = [
        (
            "Gerente del Área de Rentas",
            "gerente.rentas",
            [
                "Acceso a todos los módulos: Dashboard, Predicciones, Cargar datos, Contribuyentes y Administración.",
                "En Administración puede crear usuarios, activar/desactivar cuentas, eliminar usuarios y consultar el historial de entradas y salidas.",
                "Puede importar archivos Excel; las predicciones ML se generan solas al finalizar la carga.",
                "Visualiza indicadores globales de recaudación y morosidad.",
            ],
        ),
        (
            "Subgerente de Fiscalización",
            "fiscalizacion",
            [
                "Accede a Dashboard, Predicciones y Contribuyentes.",
                "Consulta predicciones, mapa de calor y contribuyentes de alto riesgo.",
                "Puede recalcular el modelo manualmente si se actualizaron datos por otro medio.",
                "Utiliza filtros por nivel de riesgo (alto, medio, bajo).",
            ],
        ),
        (
            "Subgerente de Recaudación",
            "recaudacion",
            [
                "Accede a Dashboard y Contribuyentes.",
                "Consulta KPIs y contribuyentes; las predicciones se actualizan al recargar datos.",
                "Busca contribuyentes por nombre, DNI/RUC o zona.",
                "Revisa estado de deuda de cada registro.",
            ],
        ),
        (
            "Subgerente de Coactivo",
            "coactivo",
            [
                "Accede a Dashboard y Predicciones.",
                "Vista filtrada: solo predicciones de riesgo ALTO.",
                "Tarjetas de prioridad máxima y tabla ordenada por probabilidad.",
                "Consulta zonas con mayor tasa de morosidad en el dashboard.",
            ],
        ),
    ]

    for name, user, steps in profiles:
        title(doc, name, 2)
        doc.add_paragraph(f"Usuario de acceso: {user}")
        for i, step in enumerate(steps, 1):
            doc.add_paragraph(f"{i}. {step}")

    title(doc, "VII. Predicciones de morosidad (todos los perfiles)", 1)
    doc.add_paragraph(
        "Las predicciones se generan de forma AUTOMÁTICA en estos casos:"
    )
    for item in [
        "Al importar un archivo Excel desde «Cargar datos» (Gerente): el sistema ejecuta ETL, "
        "actualiza PostgreSQL y corre el modelo ML sin pasos adicionales.",
        "Al iniciar el backend si existen datos tributarios en PostgreSQL pero aún no hay "
        "predicciones (por ejemplo, carga local con script SQL o Actividad 12).",
        "Al abrir el módulo Predicciones: si detecta datos sin predicciones, las genera en segundo plano.",
    ]:
        doc.add_paragraph(item, style="List Bullet")
    doc.add_paragraph(
        "El Gerente y Fiscalización pueden usar «Recalcular modelo» para forzar una nueva ejecución "
        "tras actualizar datos manualmente."
    )
    doc.add_paragraph("Contenido del módulo Predicciones:")
    for item in [
        "Tarjetas de resumen por nivel de riesgo (Alto, Medio, Bajo).",
        "Mapa de calor zona × riesgo y gráfico de distribución global.",
        "Lista priorizada de contribuyentes con mayor probabilidad de morosidad.",
        "Tabla detallada con búsqueda por nombre, DNI/RUC o zona.",
        "Paginación para consultar todos los registros.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    title(doc, "VIII. Descripción de módulos", 1)
    modules = [
        ("Dashboard", "Panel con KPIs, filtros por zona/tipo, gráficos por zona, tipo y tendencia mensual."),
        ("Predicciones", "Análisis ML: mapa de calor, KPIs, top prioridad, tabla filtrable y exportación PDF/Excel/CSV."),
        ("Cargar datos", "Importación Excel (.xlsx). Solo Gerente. Registra historial en Administración."),
        ("Contribuyentes", "Consulta paginada del padrón con búsqueda."),
        ("Administración", "Usuarios, historial de cargas Excel e historial de accesos. Solo Gerente."),
    ]
    for mod, desc in modules:
        doc.add_paragraph(f"• {mod}: {desc}")

    title(doc, "IX. Exportación de resultados", 1)
    doc.add_paragraph("En el módulo Predicciones, use los botones del encabezado:")
    for item in [
        "PDF — informe institucional con resumen y listado (hasta 500 filas en PDF; use Excel para completo).",
        "Excel — hoja Predicciones + hoja Resumen con totales por riesgo.",
        "CSV — listado completo para análisis externo.",
        "Los filtros de riesgo activos se aplican a la exportación.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    title(doc, "X. Modo claro y oscuro", 1)
    doc.add_paragraph(
        "Use el botón «Modo claro / Modo oscuro» en la barra lateral o en la cabecera "
        "para cambiar la apariencia del sistema según su preferencia."
    )

    title(doc, "XI. Solución de problemas", 1)
    problems = [
        ("Credenciales incorrectas", "Verifique usuario y contraseña. Contacte al Gerente si olvidó su clave."),
        ("Pantalla en blanco", "Recargue con Ctrl+F5. Verifique que el backend esté activo."),
        ("Sin datos en dashboard", "Confirme que la base de datos esté cargada. Gerente puede importar Excel."),
        ("Sin predicciones", "Espere unos segundos y recargue. Si hay datos en BD, el sistema las genera al iniciar. Gerente puede importar Excel o recalcular."),
        ("No ve un módulo", "Su perfil no incluye ese módulo. Solo verá las opciones autorizadas."),
    ]
    add_table(doc, ["Problema", "Solución"], problems)

    title(doc, "XII. Seguridad", 1)
    for item in [
        "No comparta su usuario ni contraseña.",
        "Cierre sesión al terminar su jornada.",
        "Reporte accesos no autorizados al Gerente del Área de Rentas.",
        "El Gerente revisa el historial de entradas, salidas e intentos fallidos en Administración.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_paragraph()
    p = doc.add_paragraph("— Fin del manual —")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.save(OUT_DOCX)
    print(f"Word: {OUT_DOCX}")


def to_pdf():
    try:
        from docx2pdf import convert
        convert(str(OUT_DOCX), str(OUT_PDF))
        print(f"PDF: {OUT_PDF}")
        return
    except Exception:
        pass
    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(str(OUT_DOCX.resolve()))
        doc.SaveAs(str(OUT_PDF.resolve()), FileFormat=17)
        doc.Close()
        word.Quit()
        print(f"PDF: {OUT_PDF}")
        return
    except Exception as exc:
        print(f"PDF no generado automáticamente: {exc}")
        print("Abra el archivo Word y guarde como PDF manualmente.")


if __name__ == "__main__":
    BASE.mkdir(parents=True, exist_ok=True)
    build_manual()
    to_pdf()
