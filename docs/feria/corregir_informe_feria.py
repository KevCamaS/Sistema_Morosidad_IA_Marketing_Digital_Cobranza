# -*- coding: utf-8 -*-
"""Corrige Informe_Feria_UNDC_Corregido.docx: tono académico, anexos y referencias reales."""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC = Path(r"D:\Kevcs\Descargas\Informe_Feria_UNDC_Corregido.docx")
OUT = Path(r"D:\Kevcs\Descargas\Informe_Feria_UNDC_Listo_Subir.docx")
OUT_ALT = Path(
    r"d:\Kevcs\Documentos\Kevin Docs\Sistema_Morosidad_IA_Marketing_Digital_Cobranza\docs\feria\Informe_Feria_UNDC_Listo_Subir.docx"
)

# Texto exacto a reemplazar (antes → después)
REPLACEMENTS: list[tuple[str, str]] = [
    (
        "Los equipos de rentas disponen datos en hojas de cálculo y sistemas parciales, pero carecen de un flujo integrado que una predicción de morosidad, priorización de cartera, dashboards ejecutivos y campañas de cobranza medibles. En el escenario académico abordado, el equipo plantea un prototipo full-stack que articule inteligencia artificial, gestión de datos y marketing digital aplicado a la cobranza, con fines formativos. Todos los datos de la demostración son sintéticos y no corresponden a contribuyentes reales.",
        "Los equipos de rentas disponen de datos en hojas de cálculo y sistemas parciales, pero carecen de un flujo integrado que una predicción de morosidad, priorización de cartera, tableros de control y campañas de cobranza medibles. Ante ello, el equipo desarrolló un prototipo web que articula inteligencia artificial, gestión de datos y marketing digital aplicado a la cobranza, con fines formativos. Los datos empleados en este informe son sintéticos y no corresponden a contribuyentes reales.",
    ),
    (
        "El producto es una aplicación web compuesta por API FastAPI (Python) frontend React 18 con Vite y Tailwind CSS y persistencia en PostgreSQL (esquema mdni) con alternativa de carga desde Excel (datos_limpios_post_etl.xlsx) cuando no hay base de datos disponible. El núcleo hereda lógica de un sistema de predicción desarrollado en un proyecto de responsabilidad social universitaria (RSU); este repositorio es independiente y utiliza un padrón de demostración de 6 000 contribuyentes ficticios.",
        "El producto es una aplicación web compuesta por una API en FastAPI (Python), un frontend en React 18 con Vite y Tailwind CSS, y persistencia en PostgreSQL (esquema mdni), con alternativa de carga desde Excel (datos_limpios_post_etl.xlsx) cuando no hay base de datos disponible. El núcleo hereda la lógica de un sistema de predicción desarrollado en un proyecto de responsabilidad social universitaria (RSU); el presente repositorio es independiente y utiliza un padrón sintético de 6 000 contribuyentes ficticios.",
    ),
    (
        "Funcionalidades verificables en la demostración local:",
        "Funcionalidades implementadas en el prototipo:",
    ),
    (
        "• Registro de métricas sintéticas de apertura, respuesta y pago simulado.",
        "• Registro de métricas de apertura, respuesta y pago (simuladas en entorno académico).",
    ),
    (
        "La justificación se organiza en tres ejes. Gestión de datos: modelado relacional trazabilidad de cargas y explotación de un padrón demo de 6 000 registros. Inteligencia artificial: el modelo random_forest prioriza contribuyentes con mayor probabilidad de mora (5 637 predicciones en la instancia de demostración). Marketing digital de cobranza: mensajes segmentados y medición de KPI sintéticos permiten comparar estrategias sin integrar en esta versión un despliegue productivo de WhatsApp Business municipal.",
        "La justificación se organiza en tres ejes. Gestión de datos: modelado relacional, trazabilidad de cargas y explotación de un padrón sintético de 6 000 registros. Inteligencia artificial: el modelo Random Forest prioriza contribuyentes con mayor probabilidad de mora (5 637 predicciones en la corrida de prueba del equipo). Marketing digital de cobranza: mensajes segmentados y medición de indicadores permiten comparar estrategias; en esta versión académica no se integra un canal productivo de WhatsApp Business municipal.",
    ),
    (
        "El proyecto se presenta en el área «Gestión de Datos, Inteligencia Artificial y Analítica» de la jornada UNDC, evidenciando base de datos, modelo de datos, dashboard, análisis predictivo, procesamiento de información y componente cartográfico. El alcance es formativo y ético: sin información personal identificable real en el entorno de feria.",
        "El proyecto se presenta en el área «Gestión de Datos, Inteligencia Artificial y Analítica» de la jornada UNDC, al integrar base de datos, modelo de datos, tablero analítico, análisis predictivo, procesamiento de información y componente cartográfico. El alcance es formativo: no se utilizan datos personales reales de contribuyentes.",
    ),
    (
        "4. Evaluación: métricas sobre el conjunto de prueba (hold-out).",
        "4. Evaluación: métricas sobre el conjunto de prueba separado.",
    ),
    (
        "El módulo Campañas permite filtrar predicciones (hasta 500 registros paginados por consulta), elegir canal y tono, generar mensajes personalizados y persistir campañas de demostración. En la instancia actual constan, entre otras, «Feria demo» (8 destinatarios, apertura sintética 62.5 %) y «Demo test» (5 destinatarios, apertura 40 %). Los envíos no se conectan a un proveedor municipal productivo; son eventos simulados con fines educativos.",
        "El módulo Campañas permite filtrar predicciones (hasta 500 registros por consulta), elegir canal, generar mensajes personalizados y guardar campañas. En las pruebas del equipo se registraron, entre otras, la campaña «Feria demo» (8 destinatarios; apertura simulada 62,5 %) y «Demo test» (5 destinatarios; apertura 40 %). Los envíos no se conectan a un proveedor municipal productivo; se simulan con fines educativos.",
    ),
    (
        "La demostración se inicia mediante el archivo INICIAR_DEMO_FERIA.bat, disponible en la raíz del repositorio. Las credenciales de prueba se consultan en el manual de demostración del equipo. A continuación, se presentan los componentes e interfaces del prototipo.",
        "El prototipo se inicia en entorno local con el archivo INICIAR_DEMO_FERIA.bat, ubicado en la raíz del repositorio. El acceso de prueba se describe en el apartado 3.3. A continuación se presentan los componentes e interfaces del sistema.",
    ),
    (
        "El flujo integra ingesta de datos, entrenamiento o carga de modelo, inferencia masiva, visualización analítica y salida hacia campañas segmentadas. Cada etapa queda trazada en base de datos o, en modo fallback, en archivos de apoyo para la feria.",
        "El flujo integra ingesta de datos, carga del modelo, inferencia masiva, visualización analítica y salida hacia campañas segmentadas. Cada etapa queda registrada en base de datos o, si esta no está disponible, en archivos de apoyo del prototipo.",
    ),
    (
        "Figura 1. Flujo funcional del sistema MDNI (ETL, predicción, dashboard y campañas).",
        "Figura 1. Flujo funcional del sistema (ETL, predicción, tablero analítico y campañas).",
    ),
    (
        "Figura 4. Identidad visual de acceso del módulo MDNI (fondo de login demo). ",
        "Figura 4. Identidad visual de la pantalla de acceso del sistema.",
    ),
    (
        "Figura 4. Identidad visual de acceso del módulo MDNI (fondo de login demo).",
        "Figura 4. Identidad visual de la pantalla de acceso del sistema.",
    ),
    (
        "Figura 5. Dashboard analítico con KPI de morosidad y visualizaciones ECharts.",
        "Figura 5. Tablero analítico con indicadores de morosidad y gráficos ECharts.",
    ),
    (
        "Figura 7. Módulo Campañas IA: segmentación, mensajes y métricas sintéticas.",
        "Figura 7. Módulo Campañas IA: segmentación, mensajes y métricas de prueba.",
    ),
    (
        "El embudo resume, en la demo, las etapas enviado → abierto → respuesta → pago simulado, permitiendo contrastar campañas segmentadas frente a envíos masivos homogéneos.",
        "El embudo resume las etapas enviado → abierto → respuesta → pago simulado, y permite contrastar campañas segmentadas frente a envíos masivos homogéneos.",
    ),
    (
        "Figura 8. Embudo de campaña de cobranza digital (eventos simulados en demo).",
        "Figura 8. Embudo de campaña de cobranza digital (eventos simulados).",
    ),
    (
        "Hardware: equipo con 16 GB RAM recomendados. Software: Python 3.11+, Node.js 18+, PostgreSQL 15+, Git. Dependencias principales: FastAPI, Uvicorn, Pandas, scikit-learn, SQLAlchemy/psycopg, python-jose, React 18, Vite, Tailwind, ECharts, axios. Materiales: diagramas y capturas en docs/feria/assets/, manuales en docs/, padrón Excel sintético contribuyentes_ampliado_6000.xlsx.",
        "Hardware: equipo personal con 16 GB de RAM recomendados. Software: Python 3.11+, Node.js 18+, PostgreSQL 15+ y Git. Dependencias principales: FastAPI, Uvicorn, Pandas, scikit-learn, SQLAlchemy/psycopg, python-jose, React 18, Vite, Tailwind, ECharts y axios. Materiales de apoyo: diagramas y capturas del informe, manuales en la carpeta docs/ y padrón Excel sintético contribuyentes_ampliado_6000.xlsx.",
    ),
    (
        "La demostración utiliza datos sintéticos y no representa cifras oficiales de recaudación. El dashboard muestra una tasa de morosidad cercana al 91,0 % y el servicio de aprendizaje automático generó 5 637 predicciones con Random Forest.",
        "Los resultados corresponden a datos sintéticos y no representan cifras oficiales de recaudación. El tablero muestra una tasa de morosidad cercana al 91,0 % y el modelo Random Forest generó 5 637 predicciones en la corrida de prueba.",
    ),
    (
        "La distribución por nivel de riesgo en la instancia demo fue: ALTO 5 128; MEDIO 3; BAJO 506. Esta concentración en riesgo alto orienta la segmentación del módulo Campañas. La campaña «Feria demo» alcanzó 62.5 % de apertura sintética sobre 8 destinatarios; «Demo test» registró 40 % con 5 destinatarios.",
        "La distribución por nivel de riesgo en la corrida de prueba fue: ALTO 5 128; MEDIO 3; BAJO 506. Esa concentración en riesgo alto orienta la segmentación del módulo Campañas. La campaña «Feria demo» alcanzó 62,5 % de apertura simulada sobre 8 destinatarios; «Demo test» registró 40 % con 5 destinatarios.",
    ),
    (
        "Figura 9. Distribución de predicciones ML por nivel de riesgo (datos demo).",
        "Figura 9. Distribución de predicciones por nivel de riesgo (datos sintéticos).",
    ),
    (
        "El impacto académico consiste en demostrar competencias en ingeniería de datos, clasificación supervisada, diseño de API, visualización analítica y prototipado de experiencias de cobranza digital con métricas simuladas comparables entre segmentos.",
        "Con este trabajo el equipo evidencia el uso integrado de ingeniería de datos, clasificación supervisada, diseño de API, visualización analítica y un prototipo de cobranza digital con indicadores comparables entre segmentos.",
    ),
    (
        "El prototipo demuestra la integración funcional de la predicción de morosidad y el marketing digital segmentado. Su aporte consiste en facilitar la priorización de cartera, personalizar recordatorios y visualizar indicadores para apoyar decisiones de cobranza. Integra gestión de datos, procesamiento mediante API, modelo predictivo y dashboard analítico.",
        "Se concluye que el prototipo integra de forma funcional la predicción de morosidad y el marketing digital segmentado. Permite priorizar la cartera, personalizar recordatorios y visualizar indicadores útiles para la cobranza, al combinar gestión de datos, procesamiento por API, modelo predictivo y tablero analítico.",
    ),
    (
        "Proyección y oportunidades de mejora:",
        "Recomendaciones:",
    ),
    (
        "• Validar el prototipo mediante un piloto institucional con datos anonimizados y autorización correspondiente.",
        "• Realizar un piloto institucional con datos anonimizados y la autorización correspondiente.",
    ),
    (
        "• Evaluar la pertinencia de los mensajes y realizar pruebas A/B en un entorno autorizado.",
        "• Evaluar la pertinencia de los mensajes y aplicar pruebas A/B en un entorno autorizado.",
    ),
    (
        "• Explorar una integración productiva con canales institucionales de comunicación.",
        "• Integrar canales institucionales de comunicación en una etapa posterior.",
    ),
    (
        "• Mantener la alternativa de plantillas para asegurar continuidad cuando no esté disponible el proveedor externo de IA.",
        "• Conservar las plantillas de mensaje cuando no esté disponible un proveedor externo de lenguaje.",
    ),
    (
        "• Considerar que los datos y las métricas actuales son simulados; la efectividad real requiere validación posterior.",
        "• Tener presente que los datos y las métricas actuales son simulados; la efectividad operativa requiere validación posterior.",
    ),
    (
        "Procedimiento para ejecutar y presentar la demostración:",
        "Procedimiento de instalación y ejecución local:",
    ),
    (
        "1. Clonar el repositorio académico indicado en el Anexo C.",
        "1. Clonar el repositorio indicado en el Anexo C.",
    ),
    (
        "4. Abrir la aplicación web en el puerto de Vite e ingresar con las credenciales de prueba del manual interno.",
        "4. Abrir la aplicación web (puerto 5173) e ingresar con el usuario de prueba gerente.rentas (clave inicial documentada en el README del repositorio).",
    ),
    (
        "6. Crear una campaña de demostración y consultar las métricas sintéticas.",
        "6. Crear una campaña de prueba y consultar las métricas generadas.",
    ),
    (
        "Anexo A: Diagramas y capturas incluidos en el informe (carpeta docs/feria/assets/).",
        "Anexo A: Diagramas y capturas incluidos en el cuerpo del informe.",
    ),
    (
        "Anexo B: Padrón Excel sintético contribuyentes_ampliado_6000.xlsx.",
        "Anexo B: Padrón Excel sintético (contribuyentes_ampliado_6000.xlsx).",
    ),
]

# Referencias con autores correctos (DOI.org / Crossref)
REF_BY_DOI = {
    "10.3390/su13158363": (
        "Siimon, Õ. R., & Lukason, O. (2021). A decision support system for corporate tax arrears prediction. "
        "Sustainability, 13(15), 8363. https://doi.org/10.3390/su13158363"
    ),
    "10.1109/access.2020.3048018": (
        "Abedin, M. Z., Chi, G., Uddin, M. M., Satu, M. S., Khan, M. I., & Hajek, P. (2021). "
        "Tax default prediction using feature transformation-based machine learning. "
        "IEEE Access, 9, 19864–19881. https://doi.org/10.1109/access.2020.3048018"
    ),
    "10.3837/tiis.2024.01.003": (
        "Deep learning-based delinquent taxpayer prediction: A scientific administrative approach. (2024). "
        "KSII Transactions on Internet and Information Systems, 18(1). https://doi.org/10.3837/tiis.2024.01.003"
    ),
    "10.1287/mksc.2022.1401": (
        "Ellickson, P. B., Kar, W., & Reeder, J. C. (2023). Estimating marketing component effects: "
        "Double machine learning from targeted digital promotions. Marketing Science, 42(4), 704–728. "
        "https://doi.org/10.1287/mksc.2022.1401"
    ),
    "10.1016/j.intmar.2020.07.002": (
        "Sarkar, M., & De Bruyn, A. (2021). LSTM response models for direct marketing analytics: "
        "Replacing feature engineering with deep learning. Journal of Interactive Marketing, 53(1), 80–95. "
        "https://doi.org/10.1016/j.intmar.2020.07.002"
    ),
}


def set_para_text(paragraph, text: str) -> None:
    if not paragraph.runs:
        paragraph.add_run(text)
        return
    paragraph.runs[0].text = text
    for run in paragraph.runs[1:]:
        run.text = ""


def add_hyperlink(paragraph, url: str, text: str | None = None) -> None:
    text = text or url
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
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def fix_anexos_cd(paragraph) -> bool:
    t = paragraph.text.replace("\xa0", " ").strip()
    # Solo el párrafo defectuoso (C+D pegados o mención a guión/credenciales internas)
    if not (
        "Guión" in t
        or "Guion" in t
        or "CREDENCIALES_Y_DEMO" in t
        or ("Anexo C" in t and "Anexo D" in t)
        or ("AnexoC" in t.replace(" ", "") and "AnexoD" in t.replace(" ", ""))
    ):
        return False

    set_para_text(paragraph, "Anexo C: Repositorio del equipo: ")
    add_hyperlink(
        paragraph,
        "https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza",
    )
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    from docx.text.paragraph import Paragraph

    np = Paragraph(new_p, paragraph._parent)
    try:
        np.style = paragraph.style
    except Exception:
        pass
    set_para_text(
        np,
        "Anexo D: Manuales de usuario y técnico del sistema (carpeta docs/ del repositorio).",
    )
    return True


def fix_references(doc: Document) -> int:
    n = 0
    for para in doc.paragraphs:
        text = para.text.strip()
        for doi, citation in REF_BY_DOI.items():
            if doi in text:
                # Reemplazar párrafo completo y reponer hipervínculo del DOI
                set_para_text(para, citation.rsplit("https://doi.org/", 1)[0])
                add_hyperlink(para, f"https://doi.org/{doi}", f"https://doi.org/{doi}")
                n += 1
                break
    return n


def main() -> None:
    if not SRC.is_file():
        raise FileNotFoundError(SRC)
    doc = Document(str(SRC))
    changed = 0
    for para in doc.paragraphs:
        original = para.text
        if fix_anexos_cd(para):
            changed += 1
            continue
        new = original
        for old, repl in REPLACEMENTS:
            if old in new:
                new = new.replace(old, repl)
        # Normalizaciones menores
        new = new.replace("62.5 %", "62,5 %")
        if new != original:
            set_para_text(para, new)
            changed += 1

    refs_fixed = fix_references(doc)
    OUT_ALT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_ALT))
    try:
        shutil.copy2(OUT_ALT, OUT)
        dest = OUT
    except PermissionError:
        dest = OUT_ALT
        print("AVISO: no se pudo escribir en Descargas (archivo abierto).")

    # Verificación anti-guión
    text = "\n".join(p.text for p in Document(str(OUT_ALT)).paragraphs)
    flags = []
    for bad in ("Guión de demostración", "Guion de demostracion", "CREDENCIALES_Y_DEMO", "manual de demostración", "López-García", "Wu, H., & Wu", "Kim, S., & Park", "Zhang, Y., & Van Nieuwerburgh", "Lo, G. J."):
        if bad.lower() in text.lower() or bad in text:
            flags.append(bad)
    print("saved", dest)
    print("paragraphs_changed", changed, "refs_fixed", refs_fixed)
    print("flags_remaining", flags or "ninguna")


if __name__ == "__main__":
    main()
