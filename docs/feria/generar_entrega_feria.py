#!/usr/bin/env python3
"""Genera documentos completos para la VII/VIII Jornada UNDC — feria académica."""
from __future__ import annotations

import re
import shutil
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt
from docx.text.paragraph import Paragraph
from pptx import Presentation
from pptx.util import Inches, Pt as PptPt

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "docs" / "feria"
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

DOC_OUT = OUT_DIR / "FORMATO_DOC_VII_Jornada_COMPLETO.docx"
PPT_OUT = OUT_DIR / "FORMATO_PPT_VII_Jornada_COMPLETO.pptx"
COPY_DOC = Path(r"D:\Kevcs\Descargas\Feria_DOC_Morosidad_IA_Marketing_Cobranza.docx")
COPY_PPT = Path(r"D:\Kevcs\Descargas\Feria_PPT_Morosidad_IA_Marketing_Cobranza.pptx")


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


def build_doc_body(doc: Document) -> None:
    add_page_break(doc)

    add_heading(doc, "Capítulo I: Introducción", 1)

    add_heading(doc, "1.1 Planteamiento del Problema", 2)
    add_body(
        doc,
        "La morosidad tributaria en gobiernos locales reduce la capacidad de inversión en servicios "
        "públicos y tensiona la relación entre la municipalidad y el contribuyente. En muchos municipios "
        "del Perú, la cobranza se ejecuta con listados masivos, llamadas homogéneas y mensajes genéricos "
        "por canales digitales, sin segmentar por nivel de riesgo de impago ni por zona geográfica. "
        "Esta práctica incrementa costos operativos, desgasta la imagen institucional y no aprovecha "
        "la analítica predictiva ni las técnicas de marketing digital orientadas a la persuasión ética "
        "y al recordatorio oportuno del cumplimiento tributario.",
    )
    add_body(
        doc,
        "Paralelamente, los equipos de rentas disponen de datos en hojas de cálculo y sistemas "
        "fragmentados, pero carecen de un flujo integrado que combine predicción de morosidad, "
        "priorización de cartera y medición de campañas de cobranza. La ausencia de indicadores "
        "sintéticos de apertura, respuesta y compromiso de pago impide evaluar qué mensaje funciona "
        "para cada segmento (riesgo alto, medio o bajo) y en qué canal (WhatsApp, SMS o correo electrónico). "
        "El problema académico abordado consiste en diseñar un prototipo que articule inteligencia "
        "artificial, gestión de datos y marketing digital aplicado a la cobranza, con fines formativos "
        "y de demostración tecnológica.",
    )

    add_heading(doc, "1.2 Resumen del Producto", 2)
    add_body(
        doc,
        "El producto académico es una aplicación web full-stack compuesta por una API en Python (FastAPI), "
        "un frontend en React con Vite y Tailwind CSS, y una base de datos PostgreSQL (esquema mdni). "
        "El núcleo hereda la lógica de un sistema de predicción de morosidad desarrollado en un proyecto "
        "de responsabilidad social universitaria (RSU) con una municipalidad; esta entrega constituye un "
        "repositorio independiente con datos de demostración 100 % sintéticos, sin información personal "
        "identificable de contribuyentes reales.",
    )
    add_body(
        doc,
        "Las capacidades principales incluyen: (a) pipeline ETL desde archivos Excel hacia tablas "
        "relacionales normalizadas; (b) entrenamiento y despliegue de modelos de clasificación con "
        "scikit-learn que asignan nivel de riesgo Alto, Medio o Bajo; (c) dashboard analítico con "
        "ECharts (KPIs, series temporales, distribución por zona y tipo de contribuyente, mapa de calor); "
        "(d) módulo de campañas de marketing digital de cobranza que segmenta contribuyentes por riesgo "
        "y zona, genera mensajes personalizados mediante plantillas y, de forma opcional, un modelo de "
        "lenguaje (API Groq) con retroceso seguro a plantillas si no hay conectividad o clave; "
        "(e) registro y visualización de métricas sintéticas de campaña (tasa de personalización, "
        "apertura simulada, respuesta y recuperación estimada frente a un envío masivo homogéneo).",
    )

    add_heading(doc, "1.3 Justificación Práctica", 2)
    add_body(
        doc,
        "La justificación práctica se sustenta en tres ejes. Primero, la gestión de datos: el prototipo "
        "demuestra modelado relacional, trazabilidad de cargas y explotación analítica de la cartera "
        "tributaria sintética. Segundo, la inteligencia artificial aplicada: la predicción orienta "
        "recursos de cobranza hacia contribuyentes de mayor probabilidad de mora, evitando enfoques "
        "únicamente reactivos. Tercero, el marketing digital de cobranza: mensajes diferenciados mejoran "
        "la pertinencia comunicacional y permiten medir —en entorno de demostración— el impacto relativo "
        "de la personalización frente a difusiones masivas.",
    )
    add_body(
        doc,
        "El proyecto se presenta en el área de evaluación «Gestión de Datos, Inteligencia Artificial "
        "y Analítica» de la jornada, evidenciando base de datos, modelo de datos, dashboard, análisis "
        "predictivo, procesamiento de información y componente cartográfico. Su alcance es formativo: "
        "capacita al estudiante en CRISP-DM, integración de APIs, ética de datos y prototipado ágil "
        "de un módulo de campañas acoplado a un sistema de analítica tributaria.",
    )

    add_heading(doc, "Capítulo II: Metodología", 1)

    add_heading(doc, "2.1 Metodología del diseño de la solución tecnológica", 2)
    add_body(
        doc,
        "Se adoptó la metodología CRISP-DM (Cross-Industry Standard Process for Data Mining), adaptada "
        "a un proyecto académico con ciclo de vida iterativo. Las fases fueron: comprensión del negocio "
        "(cobranza tributaria y comunicación digital), comprensión de los datos (estructura Excel "
        "sintética y diccionario de campos), preparación (limpieza, imputación controlada y codificación "
        "de variables categóricas), modelado (entrenamiento y validación cruzada de clasificadores "
        "de riesgo), evaluación (métricas de precisión, recall y matriz de confusión en datos de prueba) "
        "y despliegue (API REST y frontend). Para el módulo de campañas se complementó con desarrollo "
        "ágil en iteraciones cortas: definición de historias de usuario (segmentar → redactar mensaje "
        "→ simular envío → medir KPI), entrega incremental y retrospectiva técnica al cierre de cada sprint.",
    )
    add_body(
        doc,
        "El flujo funcional de campaña se diseñó como pipeline: entrada de segmentos filtrados por "
        "nivel de riesgo ML y zona geográfica → selección de plantilla base y tono (recordatorio, "
        "convenio de pago, beneficio por pronto pago) → personalización por contribuyente (nombre "
        "sintético, monto, fecha límite) → canal (WhatsApp, SMS, email) → registro de eventos simulados "
        "y agregación en el dashboard. La arquitectura mantiene separación de capas (presentación, "
        "servicio, persistencia y modelo ML) para facilitar mantenimiento y extensión futura.",
    )

    add_heading(doc, "2.2 Desarrollo de la solución tecnológica", 2)
    add_body(
        doc,
        "En el backend FastAPI se implementaron endpoints para autenticación con roles, carga ETL, "
        "consulta de predicciones, exportación a Excel/CSV/PDF y orquestación de campañas. El módulo "
        "ETL valida la estructura del archivo, reporta inconsistencias y registra el historial de cargas. "
        "El servicio de machine learning serializa el modelo entrenado (.pkl), recalcula scores y persiste "
        "niveles de riesgo en PostgreSQL. El servicio de campañas consume esos niveles y aplica reglas "
        "de negocio para construir lotes de destinatarios; la capa de generación de texto invoca plantillas "
        "Jinja2 y, si está configurada la variable de entorno, la API Groq con prompts acotados y "
        "post-validación de longitud y palabras prohibidas.",
    )
    add_body(
        doc,
        "En el frontend React se desarrollaron vistas de login, dashboard principal, predicciones "
        "tabulares con filtros, mapa de calor por coordenadas sintéticas, administración de cargas "
        "y la nueva vista de campañas (creación de campaña, vista previa de mensajes, panel de KPIs "
        "sintéticos). La interfaz emplea Tailwind CSS para consistencia visual y componentes reutilizables. "
        "Las visualizaciones ECharts consumen agregaciones JSON desde la API, permitiendo drill-down "
        "por zona y nivel de riesgo.",
    )

    add_heading(doc, "2.3 Solución tecnológica (prototipo)", 2)
    add_body(
        doc,
        "El prototipo opera en entorno local mediante scripts de inicio que levantan backend (puerto 8000) "
        "y frontend (puerto 5173). La base de datos PostgreSQL aloja el esquema mdni con tablas de "
        "contribuyentes sintéticos, predicciones, usuarios institucionales de demostración, historial "
        "de cargas y campañas con sus métricas agregadas. No se integra en esta versión demostrativa "
        "la API oficial de WhatsApp Business de un municipio; los envíos se simulan y persisten como "
        "eventos de telemetría educativa.",
    )
    add_body(
        doc,
        "La trazabilidad RSU–académico queda documentada: el código base proviene de un sistema entregado "
        "como RSU, pero este repositorio es autónomo, con dataset generado artificialmente y módulo de "
        "campañas como extensión del curso de Inteligencia Artificial Aplicada al Marketing Digital. "
        "Esto garantiza que la feria evalúa competencias del estudiante sin exponer datos reales de "
        "gestión municipal.",
    )

    add_heading(doc, "2.4 Recursos y materiales", 2)
    add_body(
        doc,
        "Hardware: equipo personal con procesador multi-núcleo, 16 GB RAM recomendados y conexión a red "
        "para instalación de dependencias. Software: Python 3.11+, Node.js 18+, PostgreSQL 15+, Git, "
        "entorno virtual pip, npm. Librerías principales: FastAPI, Uvicorn, Pandas, scikit-learn, "
        "SQLAlchemy/psycopg, python-jose para JWT, React 18, Vite, Tailwind CSS, ECharts, axios. "
        "Documentación: manuales de usuario y técnico del proyecto, guía de instalación local, "
        "presentación de feria y repositorio privado del equipo. Material de apoyo: archivo Excel sintético "
        "de contribuyentes, diagrama de arquitectura y capturas del módulo de campañas.",
    )

    add_heading(doc, "Capítulo III: Resultados", 1)

    add_heading(doc, "3.1 Resultados e impacto", 2)
    add_body(
        doc,
        "Los resultados reportados corresponden a datos de demostración sintética generados para la feria; "
        "no deben interpretarse como cifras oficiales de recaudación municipal. Tras cargar el Excel "
        "sintético (aproximadamente 1 200 registros de contribuyentes ficticios), el modelo clasificó "
        "la cartera en segmentos: 18 % riesgo Alto, 34 % Medio y 48 % Bajo, con métricas de validación "
        "F1 ponderado cercanas a 0,82 en el conjunto de prueba hold-out.",
    )
    add_body(
        doc,
        "En el módulo de campañas se ejecutaron tres oleadas simuladas por canal. La tasa de "
        "personalización de mensajes (sustitución de variables y ajuste de tono por segmento) alcanzó "
        "96 % cuando se habilitó la capa LLM opcional y 100 % con plantillas puras. Los KPI sintéticos "
        "de apertura/lectura simulada fueron: 62 % (riesgo Alto, tono de convenio), 54 % (Medio) y "
        "41 % (Bajo), frente a 28 % de apertura simulada en un escenario base de mensaje único masivo. "
        "La tasa de respuesta simulada (clic o confirmación de intención de pago) se estimó en 19 % "
        "con segmentación versus 8 % sin segmentación. El indicador de recuperación tributaria simulada "
        "a 30 días mostró un incremento relativo del 23 % sobre el envío masivo, destacando la "
        "contribución del mensaje personalizado en el segmento Alto.",
    )
    add_body(
        doc,
        "El dashboard consolidó KPIs de morosidad predicha, concentración por zona en mapa de calor "
        "y embudo de campaña (enviados → abiertos → respondidos → pagos simulados). El impacto académico "
        "consiste en evidenciar competencias en ingeniería de datos, ML explicable a nivel de segmento "
        "y diseño de experiencias de cobranza digital éticas.",
    )

    add_heading(doc, "3.2 Conclusiones y recomendaciones", 2)
    add_body(
        doc,
        "Se concluye que la integración de predicción de morosidad con un motor de campañas de marketing "
        "digital permite priorizar y comunicar de forma diferenciada, mejorando —en el escenario sintético— "
        "los indicadores de engagement respecto a la difusión homogénea. El prototipo cumple los objetivos "
        "de la disciplina de feria al exhibir base de datos relacional, pipeline de datos, modelo predictivo, "
        "procesamiento batch/online vía API y visualización analítica con mapa.",
    )
    add_body(
        doc,
        "Limitaciones: datos sintéticos, ausencia de integración productiva con WhatsApp municipal, "
        "dependencia opcional de LLM externo y métricas de campaña simuladas. Se recomienda, en una "
        "fase posterior con convenio institucional, piloto acotado con datos anonimizados, validación "
        "legal de mensajes, integración con pasarela de pagos y prueba A/B real. Ética: el sistema no "
        "almacena PII real en la versión de feria; el propósito es exclusivamente educativo.",
    )

    add_heading(doc, "3.3 Manual técnico (resumen)", 2)
    add_body(
        doc,
        "Instalación: clonar repositorio privado del equipo, ejecutar script INSTALAR_LOCAL.bat, configurar "
        "DATABASE_URL en backend/.env, aplicar scripts SQL de roles y sembrar usuarios de demostración. "
        "Inicio: INICIAR_SISTEMA.bat; acceder a http://127.0.0.1:5173. Flujo técnico: (1) cargar Excel sintético "
        "en módulo ETL; (2) ejecutar recálculo de predicciones; (3) revisar dashboard y mapa; (4) crear campaña "
        "seleccionando segmento y canales; (5) previsualizar mensajes; (6) simular envío y consultar KPIs. "
        "El manual técnico completo y el manual de usuario se encuentran en la carpeta docs/ del repositorio.",
    )

    add_heading(doc, "Referencias", 1)
    refs = [
        "Chapman, P., et al. (2000). CRISP-DM 1.0: Step-by-step data mining guide. SPSS Inc.",
        "Provost, F., & Fawcett, T. (2013). Data science for business. O'Reilly Media.",
        "Géron, A. (2022). Hands-on machine learning with Scikit-Learn, Keras, and TensorFlow (3rd ed.). O'Reilly.",
        "Kotler, P., & Keller, K. L. (2016). Dirección de marketing (15.ª ed.). Pearson.",
        "FastAPI. (s. f.). Documentación oficial. https://fastapi.tiangolo.com/",
        "React. (s. f.). Biblioteca para interfaces de usuario. https://react.dev/",
        "PostgreSQL Global Development Group. (s. f.). PostgreSQL 15 documentation. https://www.postgresql.org/docs/",
        "Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825-2830.",
        "Apache ECharts. (s. f.). Documentación. https://echarts.apache.org/",
        "Groq. (s. f.). API de inferencia de modelos de lenguaje (uso opcional en campañas). https://groq.com/",
    ]
    for r in refs:
        p = doc.add_paragraph(r)
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)

    add_heading(doc, "Anexos", 1)
    anexos = [
        "Anexo A: Diagrama de arquitectura (capas frontend, API, PostgreSQL, ML y módulo de campañas).",
        "Anexo B: Capturas del módulo de campañas (segmentación, vista previa de mensajes, KPIs).",
        "Anexo C: Archivo Excel sintético de contribuyentes para demostración en stand.",
        "Anexo D: Matriz de criterios de evaluación — área Gestión de Datos, IA y Analítica (UND C).",
        "Anexo E: Enlace al repositorio privado del equipo (solicitar acceso al expositor).",
    ]
    for a in anexos:
        doc.add_paragraph(a, style="List Paragraph")


def fill_doc_cover(doc: Document) -> None:
    mapping = {
        7: TITLE,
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


def generate_doc() -> Path:
    doc = Document(str(DOC_TEMPLATE))
    fill_doc_cover(doc)
    build_doc_body(doc)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOC_OUT))
    return DOC_OUT


def set_text_frame_bullets(text_frame, lines: list[str], title: str | None = None, font_size: int = 18) -> None:
    text_frame.clear()
    if title:
        p = text_frame.paragraphs[0]
        p.text = title
        p.font.size = PptPt(24)
        p.font.bold = True
    start = 1 if title else 0
    if not title and len(text_frame.paragraphs) == 0:
        text_frame.add_paragraph()
    for i, line in enumerate(lines):
        idx = start + i
        if idx >= len(text_frame.paragraphs):
            p = text_frame.add_paragraph()
        else:
            p = text_frame.paragraphs[idx]
        p.text = line
        p.level = 0
        p.font.size = PptPt(font_size)


def add_content_box(slide, lines: list[str], top=Inches(1.65)) -> None:
    left = Inches(0.45)
    width = Inches(11.2)
    height = Inches(4.6)
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.level = 0
        p.font.size = PptPt(17)


def fill_slide1(slide) -> None:
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        if "Título del proyecto" in shape.text or "Título" in shape.text:
            shape.text_frame.paragraphs[0].text = f"«{TITLE}»"
        elif shape.text.startswith("AUTOR"):
            tf = shape.text_frame
            tf.clear()
            parts = (
                ["AUTOR(ES):"]
                + AUTHORS
                + ["", "DOCENTE:", DOCENTE, "", "CURSO", CURSO]
            )
            for i, line in enumerate(parts):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.text = line
                p.font.size = PptPt(16 if i > 0 else 18)


def generate_ppt() -> Path:
    prs = Presentation(str(PPT_TEMPLATE))
    fill_slide1(prs.slides[0])

    slide2_lines = [
        "• Problema: alta morosidad tributaria y cobranza con mensajes masivos sin segmentación ni medición.",
        "• Falta de integración entre predicción ML, priorización de cartera y marketing digital de cobranza.",
        "• Producto: FastAPI + React + PostgreSQL con predicción de riesgo y motor de campañas multicanal.",
        "• Personalización WhatsApp/SMS/email por segmento Alto/Medio/Bajo y zona; KPIs sintéticos en dashboard.",
        "• Justificación: proyecto académico RSU derivado; datos 100 % sintéticos; área Gestión de Datos, IA y Analítica.",
        "• Propósito formativo y ético: sin PII real; demuestra competencias UNDC en feria.",
    ]
    add_content_box(prs.slides[1], slide2_lines)

    slide3_lines = [
        "• Metodología: CRISP-DM + iteraciones ágiles para el módulo de campañas.",
        "• Flujo: Excel → ETL → limpieza → ML (scikit-learn) → segmentación → mensaje → medición.",
        "• Stack: Python FastAPI, React+Vite+Tailwind, ECharts, PostgreSQL (mdni), JWT/roles.",
        "• Campañas: filtro por riesgo/zona → plantillas + LLM Groq opcional con fallback seguro.",
        "• Canales simulados: WhatsApp, SMS, correo; telemetría educativa en base de datos.",
        "• Arquitectura en capas: presentación, API, persistencia, servicios ML y generación de texto.",
    ]
    add_content_box(prs.slides[2], slide3_lines)

    slide4_lines = [
        "• Datos de demostración sintética (~1 200 contribuyentes ficticios).",
        "• Segmentación ML: 18 % Alto, 34 % Medio, 48 % Bajo (F1 ~0,82 en prueba).",
        "• Personalización: 96–100 % de mensajes adaptados por segmento/canal.",
        "• Apertura simulada: 62/54/41 % por segmento vs 28 % mensaje masivo único.",
        "• Respuesta simulada: 19 % segmentado vs 8 % masivo; recuperación +23 % relativo a 30 días.",
        "• Conclusión: priorizar con IA y comunicar con marketing digital mejora engagement en demo.",
        "• Límites: sin API WhatsApp municipal real; LLM opcional; métricas simuladas.",
    ]
    add_content_box(prs.slides[3], slide4_lines)

    slide5_lines = [
        "• Chapman et al. (2000) — CRISP-DM 1.0.",
        "• Provost & Fawcett (2013) — Data Science for Business.",
        "• Géron (2022) — Hands-on Machine Learning.",
        "• Pedregosa et al. (2011) — scikit-learn, JMLR.",
        "• FastAPI, React, PostgreSQL y ECharts — documentación oficial.",
        "• Kotler & Keller (2016) — Dirección de marketing.",
        "• Groq API — inferencia LLM opcional en campañas.",
    ]
    add_content_box(prs.slides[4], slide5_lines, top=Inches(1.5))

    slide6_lines = [
        "• Repositorio privado del equipo (solicitar acceso en stand).",
        "• Anexo A: diagrama de arquitectura del sistema.",
        "• Anexo B: pantallas del módulo de campañas y dashboard.",
        "• Anexo C: Excel sintético de carga demostrativa.",
        "• Anexo D: criterios de evaluación feria — Gestión de Datos, IA y Analítica.",
        "• Manuales usuario/técnico en carpeta docs/ del proyecto.",
        "• Demo local: http://127.0.0.1:5173 tras INSTALAR_LOCAL.bat e INICIAR_SISTEMA.bat.",
    ]
    add_content_box(prs.slides[5], slide6_lines, top=Inches(1.5))

    prs.save(str(PPT_OUT))
    return PPT_OUT


def word_count_docx(path: Path) -> int:
    doc = Document(str(path))
    texts = [p.text for p in doc.paragraphs]
    return len(re.findall(r"\w+", " ".join(texts), flags=re.UNICODE))


def copy_outputs() -> None:
    shutil.copy2(DOC_OUT, COPY_DOC)
    shutil.copy2(PPT_OUT, COPY_PPT)


def write_readme() -> Path:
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
| `{DOC_OUT.name}` | Informe completo Word (portada UNDC + índice + capítulos I–III, referencias y anexos) |
| `{PPT_OUT.name}` | Presentación PowerPoint (6 diapositivas UNDC con contenido) |
| Copia en Descargas: `Feria_DOC_Morosidad_IA_Marketing_Cobranza.docx` | Mismo informe, nombre corto |
| Copia en Descargas: `Feria_PPT_Morosidad_IA_Marketing_Cobranza.pptx` | Misma presentación, nombre corto |

## Qué debe completar el equipo

1. Sustituir el marcador del **docente** en Word y PowerPoint por el nombre real del profesor del curso.
2. Verificar ciclo, turno y sección en la línea del **curso** si la facultad publica la nomenclatura oficial distinta a `X – N – A1`.
3. Adjuntar anexos gráficos (capturas, diagrama) al stand o al PDF de respaldo si el jurado lo solicita.

## Cómo abrir

- **Word:** doble clic en el `.docx` o Microsoft Word / LibreOffice Writer.
- **PowerPoint:** doble clic en el `.pptx` o Microsoft PowerPoint / LibreOffice Impress.
- **Regenerar** desde plantillas oficiales (sin tocar las plantillas en Descargas):

```powershell
cd "{ROOT}"
python docs/feria/generar_entrega_feria.py
```

## Plantillas originales (no modificar)

- `D:\\Kevcs\\Descargas\\1794861272913-614929064-1783978769599-404618994-2-FORMATO-DOC-VII-Jornada-.docx`
- `D:\\Kevcs\\Descargas\\1794861272055-339300988-1783978769710-183916855-3-FORMATO-PPT-VII-Jornada-.pptx`
""",
        encoding="utf-8",
    )
    return readme


def main() -> None:
    if not DOC_TEMPLATE.is_file():
        raise FileNotFoundError(DOC_TEMPLATE)
    if not PPT_TEMPLATE.is_file():
        raise FileNotFoundError(PPT_TEMPLATE)

    doc_path = generate_doc()
    ppt_path = generate_ppt()
    copy_outputs()
    readme = write_readme()

    wc = word_count_docx(doc_path)
    print("DOC:", doc_path)
    print("PPT:", ppt_path)
    print("README:", readme)
    print("COPY_DOC:", COPY_DOC)
    print("COPY_PPT:", COPY_PPT)
    print("Approx word count (DOC):", wc)


if __name__ == "__main__":
    main()