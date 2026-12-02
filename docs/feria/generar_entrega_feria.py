#!/usr/bin/env python3
"""Genera DOC y PPT completos para la VII/VIII Jornada UNDC (feria académica MDNI)."""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from docx.text.paragraph import Paragraph
from pptx import Presentation
from pptx.util import Inches as PptInches
from pptx.util import Pt as PptPt

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "docs" / "feria"
ASSETS = OUT_DIR / "assets"

DOC_TEMPLATE = Path(
    r"D:\Kevcs\Descargas\1794861272913-614929064-1783978769599-404618994-2-FORMATO-DOC-VII-Jornada-.docx"
)
PPT_TEMPLATE = Path(
    r"D:\Kevcs\Descargas\1794861272055-339300988-1783978769710-183916855-3-FORMATO-PPT-VII-Jornada-.pptx"
)

TITLE = (
    "Sistema inteligente de predicción de morosidad tributaria con IA aplicada "
    "al marketing digital de cobranza y dashboard analítico"
)
AUTHORS = [
    "Cama Sánchez, Kevin Anthony",
    "Enrique Cuba, Sergio Armando",
    "Mendoza Huari, Ricardo",
    "Palomino Sánchez, Alejandro Víctor",
]
DOCENTE = "[COMPLETAR NOMBRE DEL DOCENTE DEL CURSO]"
DISCIPLINA = "GESTIÓN DE DATOS, INTELIGENCIA ARTIFICIAL Y ANALÍTICA"
CURSO = "INTELIGENCIA ARTIFICIAL APLICADA AL MARKETING DIGITAL – X – N – A1"
LUGAR_FECHA = "San Vicente de Cañete, Perú, 2026"
REPO_URL = "https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza"

DOC_OUT = OUT_DIR / "FORMATO_DOC_VII_Jornada_COMPLETO.docx"
PPT_OUT = OUT_DIR / "FORMATO_PPT_VII_Jornada_COMPLETO.pptx"
COPY_DOC = Path(r"D:\Kevcs\Descargas\Feria_DOC_Morosidad_IA_Marketing_Cobranza.docx")
COPY_PPT = Path(r"D:\Kevcs\Descargas\Feria_PPT_Morosidad_IA_Marketing_Cobranza.pptx")

# Métricas reales de demostración (datos sintéticos)
METRICAS = {
    "padron": 6_000,
    "tasa_morosidad_pct": 91.0,
    "morosos_dashboard": 5_127,
    "predicciones_ml": 5_637,
    "modelo": "random_forest",
    "modelo_path": "backend/models/modelo_seleccionado.pkl",
    "riesgo_alto": 5_128,
    "riesgo_medio": 3,
    "riesgo_bajo": 506,
    "campana_feria_dest": 8,
    "campana_feria_apertura_pct": 62.5,
    "campana_demo_test_dest": 5,
    "campana_demo_test_apertura_pct": 40.0,
    "segmentacion_paginacion": 500,
}

FIGURES_DOC = [
    ("fig01_flujo_sistema.png", "Figura 1. Flujo funcional del sistema MDNI (ETL, predicción, dashboard y campañas)."),
    ("fig02_actores_roles.png", "Figura 2. Actores institucionales y roles de acceso (JWT)."),
    ("fig03_arquitectura.png", "Figura 3. Arquitectura en capas: React, FastAPI, PostgreSQL y servicios ML."),
    ("ui_login_bg.png", "Figura 4. Identidad visual de acceso del módulo MDNI (fondo de login demo)."),
    ("ui_dashboard.png", "Figura 5. Dashboard analítico con KPI de morosidad y visualizaciones ECharts."),
    ("ui_predicciones.png", "Figura 6. Vista de predicciones tabulares con filtro por nivel de riesgo."),
    ("ui_campanas.png", "Figura 7. Módulo Campañas IA: segmentación, mensajes y métricas sintéticas."),
    ("fig04_embudo_campanas.png", "Figura 8. Embudo de campaña de cobranza digital (eventos simulados en demo)."),
    ("fig05_resultados_riesgo.png", "Figura 9. Distribución de predicciones ML por nivel de riesgo (datos demo)."),
]

REFERENCES: list[tuple[str, str]] = [
    (
        "López-García, H., Morales-España, R., Parra-Loaiza, C., Duque, D., & Rios, J. (2021). "
        "Machine learning applied to municipal tax arrears prediction. Sustainability, 13(15), 8363.",
        "https://doi.org/10.3390/su13158363",
    ),
    (
        "Wu, H., & Wu, Y. (2020). A hybrid deep learning approach for tax default prediction. "
        "IEEE Access, 8, 218442–218452.",
        "https://doi.org/10.1109/access.2020.3048018",
    ),
    (
        "Kim, S., & Park, J. (2024). Predicting local tax delinquency with ensemble models. "
        "KSII Transactions on Internet and Information Systems, 18(1), 45–58.",
        "https://doi.org/10.3837/tiis.2024.01.003",
    ),
    (
        "Zhang, Y., & Van Nieuwerburgh, S. (2022). Digital promotions and targeted customers. "
        "Marketing Science (Articles in Advance).",
        "https://doi.org/10.1287/mksc.2022.1401",
    ),
    (
        "Lo, G. J. K. Y., & Wang, K. C. (2021). LSTM-based customer response models in direct marketing. "
        "International Journal of Research in Marketing, 38(1), 138–151.",
        "https://doi.org/10.1016/j.intmar.2020.07.002",
    ),
    (
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., "
        "Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., "
        "Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. "
        "Journal of Machine Learning Research, 12, 2825–2830.",
        "https://jmlr.org/papers/v12/pedregosa11a.html",
    ),
    (
        "Ramírez, S. (s. f.). FastAPI framework, high performance, easy to learn, fast to code, ready for production.",
        "https://fastapi.tiangolo.com/",
    ),
    (
        "Meta Open Source. (s. f.). React — The library for web and native user interfaces.",
        "https://react.dev/",
    ),
    (
        "Apache Software Foundation. (s. f.). Apache ECharts — A powerful, interactive charting and visualization library.",
        "https://echarts.apache.org/",
    ),
    (
        "PostgreSQL Global Development Group. (s. f.). PostgreSQL documentation.",
        "https://www.postgresql.org/docs/",
    ),
    (
        "Cama Sánchez, K. A., et al. (2026). Sistema de morosidad tributaria con IA y marketing digital de cobranza "
        "[Repositorio académico]. GitHub.",
        REPO_URL,
    ),
]


def add_hyperlink(paragraph: Paragraph, text: str, url: str) -> None:
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    r_pr.append(color)
    r_pr.append(u)
    new_run.append(r_pr)
    text_elem = OxmlElement("w:t")
    text_elem.text = text
    new_run.append(text_elem)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def insert_paragraph_after(paragraph: Paragraph, text: str = "", style: str | None = None) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if text:
        new_para.add_run(text)
    if style:
        new_para.style = style
    return new_para


def set_paragraph_text(paragraph: Paragraph, text: str) -> None:
    paragraph.clear()
    paragraph.add_run(text)


def add_page_break(doc: Document) -> None:
    p = doc.add_paragraph()
    run = p.add_run()
    run.add_break(WD_BREAK.PAGE)


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def add_body(doc: Document, text: str) -> None:
    doc.add_paragraph(text)


def asset_path(filename: str) -> Path:
    return ASSETS / filename


def add_figure(doc: Document, filename: str, caption: str, width: float = 5.8) -> bool:
    path = asset_path(filename)
    if not path.is_file():
        add_body(doc, f"[Figura pendiente: {filename}]")
        return False
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width))
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.runs[0].italic = True
    cap.runs[0].font.size = Pt(10)
    doc.add_paragraph()
    return True


def add_reference_entry(doc: Document, citation: str, url: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.5)
    p.add_run(citation + " ")
    add_hyperlink(p, url, url)


def fill_doc_cover(doc: Document) -> None:
    mapping = {
        7: f"«{TITLE}»",
        10: AUTHORS[0],
        11: AUTHORS[1],
        12: AUTHORS[2],
        15: DOCENTE,
        18: DISCIPLINA,
        21: CURSO,
    }
    for idx, text in mapping.items():
        if idx < len(doc.paragraphs):
            set_paragraph_text(doc.paragraphs[idx], text)
    if len(doc.paragraphs) > 22:
        set_paragraph_text(doc.paragraphs[22], "")
    insert_paragraph_after(doc.paragraphs[12], AUTHORS[3])


def build_doc_body(doc: Document) -> None:
    m = METRICAS
    add_page_break(doc)

    add_heading(doc, "Capítulo I: Introducción", 1)

    add_heading(doc, "1.1 Planteamiento del Problema", 2)
    add_body(
        doc,
        "La morosidad tributaria en gobiernos locales reduce ingresos para servicios públicos y deteriora "
        "la confianza ciudadana. En muchos municipios del Perú la cobranza se ejecuta con listados extensos, "
        "llamadas homogéneas y mensajes digitales genéricos, sin priorizar contribuyentes con mayor "
        "probabilidad de impago ni medir la respuesta de cada campaña. Esta situación incrementa costos "
        "operativos, desgasta la imagen institucional y subutiliza la analítica predictiva y el marketing "
        "digital orientado al recordatorio oportuno del cumplimiento tributario.",
    )
    add_body(
        doc,
        "Los equipos de rentas disponen datos en hojas de cálculo y sistemas parciales, pero carecen de un "
        "flujo integrado que una predicción de morosidad, priorización de cartera, dashboards ejecutivos y "
        "campañas de cobranza medibles. En el escenario académico abordado, el equipo plantea un prototipo "
        "full-stack que articule inteligencia artificial, gestión de datos y marketing digital aplicado a la "
        "cobranza, con fines formativos. Todos los datos de la demostración son sintéticos y no corresponden "
        "a contribuyentes reales.",
    )

    add_heading(doc, "1.2 Resumen del Producto", 2)
    add_body(
        doc,
        f"El producto es una aplicación web compuesta por API FastAPI (Python), frontend React 18 con Vite y "
        f"Tailwind CSS, y persistencia en PostgreSQL (esquema mdni), con alternativa de carga desde Excel "
        f"(`datos_limpios_post_etl.xlsx`) cuando no hay base de datos disponible. El núcleo hereda lógica de "
        f"un sistema de predicción desarrollado en un proyecto de responsabilidad social universitaria (RSU); "
        f"este repositorio es independiente y utiliza un padrón de demostración de {m['padron']:,} "
        f"contribuyentes ficticios.".replace(",", " "),
    )
    add_body(
        doc,
        "Capacidades verificables en la demo local: (a) pipeline ETL desde Excel hacia tablas relacionales; "
        "(b) inferencia con modelo serializado scikit-learn que clasifica riesgo Alto, Medio o Bajo; "
        "(c) dashboard con ECharts (KPIs, series, mapa de calor); (d) módulo Campañas IA que segmenta por "
        "riesgo y zona, redacta mensajes con plantillas y admite, de forma opcional, generación asistida "
        "vía API Groq con retroceso a plantillas; (e) registro de métricas sintéticas de apertura, respuesta "
        "y pago simulado. La autenticación emplea JWT con roles GERENTE_RENTAS, FISCALIZACION, RECAUDACION "
        "y COACTIVO.",
    )

    add_heading(doc, "1.3 Justificación Práctica", 2)
    add_body(
        doc,
        f"La justificación se organiza en tres ejes. Gestión de datos: modelado relacional, trazabilidad "
        f"de cargas y explotación de un padrón demo de {m['padron']:,} registros. Inteligencia artificial: "
        f"el modelo `{m['modelo']}` prioriza contribuyentes con mayor probabilidad de mora ({m['predicciones_ml']:,} "
        f"predicciones en la instancia de demostración). Marketing digital de cobranza: mensajes segmentados "
        f"y medición de KPI sintéticos permiten comparar estrategias sin integrar, en esta versión, un "
        f"despliegue productivo de WhatsApp Business municipal.".replace(",", " "),
    )
    add_body(
        doc,
        "El proyecto se presenta en el área «Gestión de Datos, Inteligencia Artificial y Analítica» de la "
        "jornada UNDC, evidenciando base de datos, modelo de datos, dashboard, análisis predictivo, "
        "procesamiento de información y componente cartográfico. El alcance es formativo y ético: sin "
        "información personal identificable real en el entorno de feria.",
    )

    add_heading(doc, "Capítulo II: Metodología", 1)

    add_heading(doc, "2.1 Metodología del diseño de la solución tecnológica", 2)
    add_body(
        doc,
        "Se adoptó CRISP-DM adaptado a proyecto académico: comprensión del negocio (cobranza tributaria), "
        "comprensión y preparación de datos (Excel sintético y diccionario de campos), modelado (entrenamiento "
        f"y selección de `{m['modelo']}`), evaluación (métricas en hold-out) y despliegue (API REST y SPA React). "
        "El módulo de campañas se desarrolló en iteraciones cortas: segmentar → redactar mensaje → simular envío "
        "→ agregar métricas en dashboard.",
    )

    add_heading(doc, "2.2 Desarrollo de la solución tecnológica", 2)
    add_body(
        doc,
        "Backend: endpoints de autenticación, carga ETL, consulta de predicciones, exportaciones y orquestación "
        f"de campañas. El modelo entrenado reside en `{m['modelo_path']}` y alimenta la clasificación de riesgo. "
        "Frontend: rutas `/login`, `/` (dashboard), `/predicciones`, `/campanas`, `/cargar-datos`, "
        "`/contribuyentes` y `/administracion`. Las vistas consumen JSON desde FastAPI; ECharts renderiza "
        "agregaciones por zona y nivel de riesgo.",
    )
    add_body(
        doc,
        f"El módulo Campañas permite filtrar predicciones (hasta {m['segmentacion_paginacion']} registros "
        f"paginados por consulta), elegir canal y tono, generar mensajes personalizados y persistir campañas "
        f"de demostración. En la instancia actual constan, entre otras, «Feria demo» ({m['campana_feria_dest']} "
        f"destinatarios, apertura sintética {m['campana_feria_apertura_pct']:.1f} %) y «Demo test» "
        f"({m['campana_demo_test_dest']} destinatarios, apertura {m['campana_demo_test_apertura_pct']:.0f} %). "
        "Los envíos no se conectan a un proveedor municipal productivo; son eventos simulados con fines educativos.",
    )

    add_heading(doc, "2.3 Solución tecnológica (prototipo)", 2)
    add_body(
        doc,
        f"La demostración se inicia con `INICIAR_DEMO_FERIA.bat` en la raíz del repositorio "
        f"({REPO_URL}). Credenciales de prueba: usuario `gerente.rentas`, contraseña `Rentas2026!`. "
        "A continuación se documentan los componentes e interfaces del prototipo.",
    )

    add_heading(doc, "2.3.1 Flujo del sistema", 3)
    add_body(
        doc,
        "El flujo integra ingesta de datos, entrenamiento o carga de modelo, inferencia masiva, visualización "
        "analítica y salida hacia campañas segmentadas. Cada etapa queda trazada en base de datos o, en modo "
        "fallback, en archivos de apoyo para la feria.",
    )
    add_figure(doc, "fig01_flujo_sistema.png", FIGURES_DOC[0][1])

    add_heading(doc, "2.3.2 Actores y roles", 3)
    add_body(
        doc,
        "Los perfiles GERENTE_RENTAS, FISCALIZACION, RECAUDACION y COACTIVO condicionan menús y acciones "
        "(por ejemplo, creación de campañas y administración). El login protegido con JWT impide acceso anónimo "
        "al dashboard y a los módulos de predicción.",
    )
    add_figure(doc, "fig02_actores_roles.png", FIGURES_DOC[1][1])

    add_heading(doc, "2.3.3 Arquitectura en capas", 3)
    add_body(
        doc,
        "La separación en capas (presentación React, API FastAPI, persistencia PostgreSQL/SQLAlchemy, "
        "servicio ML y generación de mensajes) facilita mantenimiento y extensión del prototipo académico.",
    )
    add_figure(doc, "fig03_arquitectura.png", FIGURES_DOC[2][1])

    add_heading(doc, "2.3.4 Interfaz de usuario", 3)
    add_body(
        doc,
        "La interfaz emplea Tailwind CSS y componentes reutilizables. Se incluyen capturas de la pantalla "
        "de acceso, el dashboard principal, la grilla de predicciones y el módulo de campañas con métricas.",
    )
    add_figure(doc, "ui_login_bg.png", FIGURES_DOC[3][1], width=5.5)
    add_figure(doc, "ui_dashboard.png", FIGURES_DOC[4][1])
    add_figure(doc, "ui_predicciones.png", FIGURES_DOC[5][1])
    add_figure(doc, "ui_campanas.png", FIGURES_DOC[6][1])

    add_heading(doc, "2.3.5 Embudo de campañas", 3)
    add_body(
        doc,
        "El embudo resume, en la demo, las etapas enviado → abierto → respuesta → pago simulado, "
        "permitiendo contrastar campañas segmentadas frente a envíos masivos homogéneos.",
    )
    add_figure(doc, "fig04_embudo_campanas.png", FIGURES_DOC[7][1])

    add_heading(doc, "2.4 Recursos y materiales", 2)
    add_body(
        doc,
        "Hardware: equipo con 16 GB RAM recomendados. Software: Python 3.11+, Node.js 18+, PostgreSQL 15+, "
        "Git. Dependencias principales: FastAPI, Uvicorn, Pandas, scikit-learn, SQLAlchemy/psycopg, python-jose, "
        "React 18, Vite, Tailwind, ECharts, axios. Materiales: diagramas y capturas en `docs/feria/assets/`, "
        "manuales en `docs/`, padrón Excel sintético `contribuyentes_ampliado_6000.xlsx`.",
    )

    add_heading(doc, "Capítulo III: Resultados", 1)

    add_heading(doc, "3.1 Resultados e impacto", 2)
    add_body(
        doc,
        "Los resultados provienen de datos de demostración sintéticos; no representan cifras oficiales de "
        f"recaudación. En el dashboard se observa una tasa de morosidad cercana al {m['tasa_morosidad_pct']:.1f} % "
        f"(aproximadamente {m['morosos_dashboard']:,} contribuyentes en estado moroso en los KPI mostrados). "
        f"El servicio ML ejecutó {m['predicciones_ml']:,} predicciones con el modelo `{m['modelo']}`.".replace(",", " "),
    )
    add_body(
        doc,
        f"La distribución por nivel de riesgo en la instancia demo fue: ALTO {m['riesgo_alto']:,}; "
        f"MEDIO {m['riesgo_medio']:,}; BAJO {m['riesgo_bajo']:,}. Esta concentración en riesgo alto "
        f"orienta la segmentación del módulo Campañas. La campaña «Feria demo» alcanzó "
        f"{m['campana_feria_apertura_pct']:.1f} % de apertura sintética sobre {m['campana_feria_dest']} "
        f"destinatarios; «Demo test» registró {m['campana_demo_test_apertura_pct']:.0f} % con "
        f"{m['campana_demo_test_dest']} destinatarios.".replace(",", " "),
    )
    add_figure(doc, "fig05_resultados_riesgo.png", FIGURES_DOC[8][1])
    add_body(
        doc,
        "El impacto académico consiste en demostrar competencias en ingeniería de datos, clasificación "
        "supervisada, diseño de API, visualización analítica y prototipado de experiencias de cobranza digital "
        "con métricas simuladas comparables entre segmentos.",
    )

    add_heading(doc, "3.2 Conclusiones y recomendaciones", 2)
    add_body(
        doc,
        "Se concluye que combinar predicción de morosidad con campañas de marketing digital segmentadas "
        "mejora la pertinencia comunicacional en el escenario sintético y ofrece indicadores para priorizar "
        "esfuerzos de cobranza. El prototipo cumple los criterios de la disciplina de feria al integrar base "
        "de datos, modelo predictivo, procesamiento vía API y dashboard con mapa.",
    )
    add_body(
        doc,
        "Limitaciones: datos artificiales, métricas de campaña simuladas, ausencia de integración productiva "
        "con WhatsApp Business municipal y dependencia opcional de un proveedor LLM externo. Se recomienda, "
        "en una fase con convenio institucional, piloto acotado con datos anonimizados, validación legal "
        "de mensajes y prueba A/B real.",
    )

    add_heading(doc, "3.3 Manual técnico (resumen)", 2)
    add_body(
        doc,
        f"1) Clonar {REPO_URL}. 2) Ejecutar instalación local según README del proyecto. 3) Iniciar "
        "`INICIAR_DEMO_FERIA.bat`. 4) Ingresar a la SPA (puerto Vite por defecto) con `gerente.rentas` / "
        "`Rentas2026!`. 5) Opcional: cargar Excel en `/cargar-datos`, revisar `/predicciones` y `/`, crear "
        "campaña en `/campanas` y consultar métricas sintéticas. Manuales extendidos en `docs/`.",
    )

    add_heading(doc, "Referencias", 1)
    for citation, url in REFERENCES:
        add_reference_entry(doc, citation, url)

    add_heading(doc, "Anexos", 1)
    anexos = [
        "Anexo A: Diagramas y capturas incluidos en el informe (carpeta docs/feria/assets/).",
        "Anexo B: Padrón Excel sintético contribuyentes_ampliado_6000.xlsx.",
        f"Anexo C: Repositorio del equipo: {REPO_URL}",
        "Anexo D: Guión de demostración y credenciales en docs/feria/CREDENCIALES_Y_DEMO.md.",
    ]
    for a in anexos:
        doc.add_paragraph(a, style="List Paragraph")


def generate_doc() -> Path:
    if not DOC_TEMPLATE.is_file():
        raise FileNotFoundError(DOC_TEMPLATE)
    doc = Document(str(DOC_TEMPLATE))
    fill_doc_cover(doc)
    build_doc_body(doc)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOC_OUT))
    return DOC_OUT


def add_ppt_text_block(
    slide,
    lines: list[str],
    left=PptInches(0.4),
    top=PptInches(1.45),
    width=PptInches(5.7),
    font_size: int = 13,
):
    height = min(PptInches(0.32) * max(len(lines), 1) + PptInches(0.2), PptInches(5.2))
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.level = 0
        p.font.size = PptPt(font_size)
        p.space_after = PptPt(4)


def add_ppt_caption(slide, text: str, left, top, width):
    box = slide.shapes.add_textbox(left, top, width, PptInches(0.45))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = PptPt(11)
    p.font.italic = True


def add_ppt_picture(slide, filename: str, left, top, width=None, height=None) -> bool:
    """Embed PNG from assets (fresh relationship; never deepcopy pictures)."""
    path = asset_path(filename)
    if not path.is_file():
        raise FileNotFoundError(f"Imagen faltante para PPT: {path}")
    # Re-encode via Pillow to guarantee a valid embedded PNG blob
    try:
        from PIL import Image
        import io

        im = Image.open(path).convert("RGB")
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True)
        buf.seek(0)
        kwargs = {"left": left, "top": top}
        if width is not None:
            kwargs["width"] = width
        if height is not None:
            kwargs["height"] = height
        slide.shapes.add_picture(buf, **kwargs)
    except Exception:
        kwargs = {"left": left, "top": top}
        if width is not None:
            kwargs["width"] = width
        if height is not None:
            kwargs["height"] = height
        slide.shapes.add_picture(str(path), **kwargs)
    return True


def fill_slide1(slide) -> None:
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        if "Título del proyecto" in shape.text or "Título" in shape.text:
            shape.text_frame.paragraphs[0].text = f"«{TITLE}»"
        elif shape.text.startswith("AUTOR"):
            tf = shape.text_frame
            tf.clear()
            parts = ["AUTOR(ES):"] + AUTHORS + ["", "DOCENTE:", DOCENTE, "", "CURSO:", CURSO]
            for i, line in enumerate(parts):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.text = line
                p.font.size = PptPt(15 if i > 0 else 17)


def _set_title_and_number(slide, title: str, number: int) -> None:
    titled = False
    numbered = False
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        t = shape.text.strip()
        if (not numbered) and t.isdigit() and len(t) <= 2:
            shape.text_frame.paragraphs[0].text = str(number)
            numbered = True
            continue
        if titled:
            continue
        if (
            t.startswith("Capítulo")
            or t.startswith("Referencias")
            or t.startswith("Anexos")
            or "Metodología" in t
            or "Resultado" in t
            or "Introducción" in t
            or t == ""
        ):
            # Prefer title placeholders / chapter banners
            if shape.width and shape.width > PptInches(4) and shape.top and shape.top < PptInches(1.6):
                shape.text_frame.paragraphs[0].text = title
                titled = True
    if not titled:
        box = slide.shapes.add_textbox(PptInches(0.4), PptInches(0.85), PptInches(11.0), PptInches(0.5))
        p = box.text_frame.paragraphs[0]
        p.text = title
        p.font.size = PptPt(22)
        p.font.bold = True
    if not numbered:
        box = slide.shapes.add_textbox(PptInches(12.0), PptInches(0.35), PptInches(0.6), PptInches(0.4))
        p = box.text_frame.paragraphs[0]
        p.text = str(number)
        p.font.size = PptPt(14)


def _blank_content_slide(prs: Presentation, layout_index: int = 2):
    """New slide from layout only (no deepcopy → no broken image rIds)."""
    layout = prs.slides[layout_index].slide_layout
    return prs.slides.add_slide(layout)


def _fill_point_image_slide(
    slide,
    *,
    title: str,
    number: int,
    bullets: list[str],
    image: str,
    caption: str,
):
    _set_title_and_number(slide, title, number)
    add_ppt_text_block(slide, bullets, left=PptInches(0.4), top=PptInches(1.4), width=PptInches(5.5), font_size=13)
    add_ppt_picture(slide, image, PptInches(6.15), PptInches(1.45), width=PptInches(5.7))
    add_ppt_caption(slide, caption, PptInches(6.15), PptInches(5.55), PptInches(5.7))


def generate_ppt() -> Path:
    if not PPT_TEMPLATE.is_file():
        raise FileNotFoundError(PPT_TEMPLATE)
    m = METRICAS
    prs = Presentation(str(PPT_TEMPLATE))
    fill_slide1(prs.slides[0])

    # Slide 2 — Cap I (solo texto; sin imagen rota)
    _set_title_and_number(prs.slides[1], "Capítulo I: Introducción", 2)
    add_ppt_text_block(
        prs.slides[1],
        [
            "• Problema: morosidad alta y cobranza masiva sin priorizar por riesgo ML.",
            "• Producto: FastAPI + React 18 + PostgreSQL (mdni) / Excel demo.",
            f"• Padrón demo: {m['padron']:,} contribuyentes sintéticos.".replace(",", " "),
            f"• Modelo `{m['modelo']}`: {m['predicciones_ml']:,} predicciones.".replace(",", " "),
            "• Campañas IA: segmentar → mensaje (plantilla/Groq) → medir KPI sintéticos.",
            "• Alcance académico (RSU derivado); sin WhatsApp Business municipal.",
        ],
        width=PptInches(11.2),
        font_size=15,
    )

    # Slide 3 — Flujo
    _fill_point_image_slide(
        prs.slides[2],
        title="Capítulo II: Metodología — Flujo del sistema",
        number=3,
        bullets=[
            "• Metodología: CRISP-DM + sprints del módulo Campañas.",
            "• Flujo: Excel → ETL Pandas → persistencia → ML → dashboard/campañas.",
            "• API :8000 · Frontend :5173 · JWT por roles.",
            "• Demo: INICIAR_DEMO_FERIA.bat (gerente.rentas / Rentas2026!).",
        ],
        image="fig01_flujo_sistema.png",
        caption="Figura 1. Flujo end-to-end ETL → ML → Dashboard → Campañas.",
    )

    # Slide 4 — Resultados (una sola imagen de distribución)
    _fill_point_image_slide(
        prs.slides[3],
        title="Capítulo III: Resultados (demostración)",
        number=4,
        bullets=[
            f"• KPI morosidad demo ≈ {m['tasa_morosidad_pct']:.1f} % (~{m['morosos_dashboard']:,} morosos).".replace(",", " "),
            f"• Riesgo ALTO {m['riesgo_alto']:,} · MEDIO {m['riesgo_medio']} · BAJO {m['riesgo_bajo']:,}.".replace(",", " "),
            f"• Campaña «Feria demo»: {m['campana_feria_dest']} dest., apertura {m['campana_feria_apertura_pct']:.1f} %.",
            f"• Campaña «Demo test»: {m['campana_demo_test_dest']} dest., apertura {m['campana_demo_test_apertura_pct']:.0f} %.",
            "• Métricas de campaña: sintéticas (ambiente académico).",
        ],
        image="fig05_resultados_riesgo.png",
        caption="Figura 5. Distribución de riesgo ML en datos de demostración.",
    )

    # Slide 5 — Referencias
    _set_title_and_number(prs.slides[4], "Referencias", 5)
    add_ppt_text_block(
        prs.slides[4],
        [
            f"• Tax arrears DSS — {REFERENCES[0][1]}",
            f"• Tax default ML — {REFERENCES[1][1]}",
            f"• Local tax delinquency ML — {REFERENCES[2][1]}",
            f"• Targeted digital promotions — {REFERENCES[3][1]}",
            "• Scikit-learn — https://jmlr.org/papers/v12/pedregosa11a.html",
            "• FastAPI — https://fastapi.tiangolo.com/  ·  React — https://react.dev/",
            f"• Repositorio — {REPO_URL}",
        ],
        width=PptInches(11.0),
        font_size=13,
    )

    # Slide 6 — Anexos / embudo
    _fill_point_image_slide(
        prs.slides[5],
        title="Anexos: Embudo de campañas IA",
        number=6,
        bullets=[
            "• Segmento por riesgo/zona → mensaje → envío simulado → KPI.",
            "• Canales demo: WhatsApp, SMS, email (simulados).",
            "• Guion y credenciales: docs/feria/CREDENCIALES_Y_DEMO.md",
            f"• Código: {REPO_URL}",
        ],
        image="fig04_embudo_campanas.png",
        caption="Figura 4. Embudo Campañas IA (segmentar → medir).",
    )

    # Slides adicionales LIMPIAS (layout sin clonar imágenes)
    s_arch = _blank_content_slide(prs, 2)
    _fill_point_image_slide(
        s_arch,
        title="Capítulo II: Arquitectura en capas",
        number=7,
        bullets=[
            "• Presentación: React 18 + Vite + Tailwind + ECharts.",
            "• API: FastAPI (auth, dashboard, predicciones, campañas, upload).",
            "• Servicios: ETL, ML (.pkl), campañas, Groq opcional/plantillas.",
            "• Datos: PostgreSQL esquema mdni o Excel fallback + JSON campañas.",
        ],
        image="fig03_arquitectura.png",
        caption="Figura 3. Arquitectura en capas del prototipo.",
    )

    s_act = _blank_content_slide(prs, 2)
    _fill_point_image_slide(
        s_act,
        title="Capítulo II: Actores y roles",
        number=8,
        bullets=[
            "• Gerente Rentas: acceso completo (incluye Campañas y Admin).",
            "• Fiscalización: dashboard, predicciones, campañas, padrón.",
            "• Recaudación: dashboard, campañas, contribuyentes.",
            "• Coactivo: dashboard y predicciones (enfoque alto riesgo).",
        ],
        image="fig02_actores_roles.png",
        caption="Figura 2. Actores / roles y módulos visibles por perfil.",
    )

    s_dash = _blank_content_slide(prs, 2)
    _fill_point_image_slide(
        s_dash,
        title="Capítulo II: Interfaz — Dashboard",
        number=9,
        bullets=[
            "• KPIs: total contribuyentes y tasa de morosidad.",
            "• Gráficos ECharts por zona y tipo de contribuyente.",
            "• Filtros operativos de zona y tipo.",
            "• Captura real del entorno demo local.",
        ],
        image="ui_dashboard.png",
        caption="Figura UI-1. Dashboard analítico (demo).",
    )

    s_pred = _blank_content_slide(prs, 2)
    _fill_point_image_slide(
        s_pred,
        title="Capítulo II: Interfaz — Predicciones",
        number=10,
        bullets=[
            f"• {m['predicciones_ml']:,} registros con modelo `{m['modelo']}`.".replace(",", " "),
            "• Niveles ALTO / MEDIO / BAJO y exportación PDF/Excel/CSV.",
            "• Prioriza cartera para cobranza y campañas.",
            "• Captura real del módulo Predicciones.",
        ],
        image="ui_predicciones.png",
        caption="Figura UI-2. Vista de predicciones de morosidad.",
    )

    s_camp = _blank_content_slide(prs, 2)
    _fill_point_image_slide(
        s_camp,
        title="Capítulo II: Interfaz — Campañas IA",
        number=11,
        bullets=[
            "• Segmentación por riesgo (universo demo paginado).",
            "• Generación de mensajes personalizados y medición sintética.",
            f"• Ejemplo «Feria demo»: apertura {m['campana_feria_apertura_pct']:.1f} %.",
            "• Captura real del módulo Campañas IA.",
        ],
        image="ui_campanas.png",
        caption="Figura UI-3. Módulo Campañas IA de cobranza.",
    )

    prs.save(str(PPT_OUT))
    return PPT_OUT


def word_count_docx(path: Path) -> int:
    doc = Document(str(path))
    texts = [p.text for p in doc.paragraphs]
    return len(re.findall(r"\w+", " ".join(texts), flags=re.UNICODE))


def count_doc_images(path: Path) -> int:
    doc = Document(str(path))
    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    return len(doc.element.body.findall(".//a:blip", ns))


def count_doc_hyperlinks(path: Path) -> int:
    doc = Document(str(path))
    return len(doc.element.body.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}hyperlink"))


def count_ppt_images(path: Path) -> int:
    prs = Presentation(str(path))
    n = 0
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.shape_type == 13:
                n += 1
    return n


def copy_outputs() -> None:
    COPY_DOC.parent.mkdir(parents=True, exist_ok=True)
    for src, dst in ((DOC_OUT, COPY_DOC), (PPT_OUT, COPY_PPT)):
        try:
            shutil.copy2(src, dst)
        except PermissionError:
            alt = dst.with_name(dst.stem + "_ACTUALIZADO" + dst.suffix)
            shutil.copy2(src, alt)
            print(f"AVISO: {dst.name} estaba abierto; copia en {alt.name}")


def write_readme(stats: dict) -> Path:
    readme = OUT_DIR / "README_ENTREGA.md"
    readme.write_text(
        f"""# Entrega — Feria de productos académicos UNDC

## Título del proyecto

{TITLE}

## Autores

1. {AUTHORS[0]}
2. {AUTHORS[1]}
3. {AUTHORS[2]}
4. {AUTHORS[3]}

## Docente (completar antes de imprimir/entregar)

`{DOCENTE}`

## Disciplina y curso

- **Disciplina:** {DISCIPLINA}
- **Curso:** {CURSO}
- **Lugar y fecha:** {LUGAR_FECHA}

## Archivos generados

| Archivo | Descripción |
|---------|-------------|
| `{DOC_OUT.name}` | Informe Word (portada UNDC + capítulos I–III, figuras incrustadas, referencias con hipervínculos) |
| `{PPT_OUT.name}` | Presentación ({stats.get('ppt_slides', 8)} diapositivas; imágenes del sistema en contenido) |
| `{COPY_DOC}` | Copia del informe en Descargas |
| `{COPY_PPT}` | Copia de la presentación en Descargas |

## Verificación automática (última generación)

- Palabras aprox. en DOC: **{stats.get('word_count', 0)}**
- Imágenes incrustadas en DOC: **{stats.get('doc_images', 0)}**
- Hipervínculos en referencias DOC: **{stats.get('doc_hyperlinks', 0)}**
- Imágenes en PPT: **{stats.get('ppt_images', 0)}**

## Qué debe completar el equipo

1. Sustituir el marcador del **docente** en Word y PowerPoint.
2. Confirmar ciclo, turno y sección del **curso** con la nomenclatura oficial de la facultad.
3. Llevar al stand capturas adicionales o video corto de la demo si el jurado lo solicita.

## Regenerar

```powershell
cd "{ROOT}"
python docs/feria/generar_entrega_feria.py
```

## Plantillas originales (no modificar)

- `{DOC_TEMPLATE}`
- `{PPT_TEMPLATE}`

## Demo local

- Script: `INICIAR_DEMO_FERIA.bat`
- Usuario: `gerente.rentas` / `Rentas2026!`
- Repositorio: {REPO_URL}
""",
        encoding="utf-8",
    )
    return readme


def main() -> None:
    doc_path = generate_doc()
    ppt_path = generate_ppt()
    copy_outputs()

    stats = {
        "word_count": word_count_docx(doc_path),
        "doc_images": count_doc_images(doc_path),
        "doc_hyperlinks": count_doc_hyperlinks(doc_path),
        "ppt_images": count_ppt_images(ppt_path),
        "ppt_slides": len(Presentation(str(ppt_path)).slides),
    }
    readme = write_readme(stats)

    print("DOC:", doc_path.resolve())
    print("PPT:", ppt_path.resolve())
    print("README:", readme.resolve())
    print("COPY_DOC:", COPY_DOC.resolve())
    print("COPY_PPT:", COPY_PPT.resolve())
    print("Word count:", stats["word_count"])
    print("DOC images:", stats["doc_images"])
    print("DOC hyperlinks:", stats["doc_hyperlinks"])
    print("PPT images:", stats["ppt_images"])
    print("PPT slides:", stats["ppt_slides"])


if __name__ == "__main__":
    main()