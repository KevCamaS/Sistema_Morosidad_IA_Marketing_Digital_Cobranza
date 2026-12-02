# -*- coding: utf-8 -*-
"""Limpia anexos duplicados del informe listo para subir."""
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC = Path(
    r"d:\Kevcs\Documentos\Kevin Docs\Sistema_Morosidad_IA_Marketing_Digital_Cobranza\docs\feria\Informe_Feria_UNDC_Listo_Subir.docx"
)
OUT_DESC = Path(r"D:\Kevcs\Descargas\Informe_Feria_UNDC_Listo_Subir.docx")


def set_para_text(paragraph, text: str) -> None:
    if not paragraph.runs:
        paragraph.add_run(text)
        return
    paragraph.runs[0].text = text
    for run in paragraph.runs[1:]:
        run.text = ""


def add_hyperlink(paragraph, url: str) -> None:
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
    t.text = url
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def main() -> None:
    doc = Document(str(SRC))
    # Eliminar párrafos Anexo C/D que estén ANTES del heading Anexos
    seen_anexos_heading = False
    to_delete = []
    for para in doc.paragraphs:
        t = para.text.strip()
        if t == "Anexos":
            seen_anexos_heading = True
            continue
        if not seen_anexos_heading and (t.startswith("Anexo C") or t.startswith("Anexo D")):
            to_delete.append(para)
            continue
        if seen_anexos_heading and (t.startswith("Anexo C") or t.startswith("Anexo D")):
            to_delete.append(para)

    for para in to_delete:
        el = para._element
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)

    # Tras Anexos A y B, agregar C y D limpios una sola vez
    last_b = None
    for para in doc.paragraphs:
        if para.text.strip().startswith("Anexo B"):
            last_b = para
    if last_b is not None:
        # C
        from docx.text.paragraph import Paragraph

        el_c = OxmlElement("w:p")
        last_b._p.addnext(el_c)
        p_c = Paragraph(el_c, last_b._parent)
        try:
            p_c.style = last_b.style
        except Exception:
            pass
        set_para_text(p_c, "Anexo C: Repositorio del equipo: ")
        add_hyperlink(p_c, "https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza")

        el_d = OxmlElement("w:p")
        el_c.addnext(el_d)
        p_d = Paragraph(el_d, last_b._parent)
        try:
            p_d.style = last_b.style
        except Exception:
            pass
        set_para_text(
            p_d,
            "Anexo D: Manuales de usuario y técnico del sistema (carpeta docs/ del repositorio).",
        )

    doc.save(str(SRC))
    try:
        shutil.copy2(SRC, OUT_DESC)
        print("saved", OUT_DESC)
    except PermissionError:
        print("saved_only", SRC)

    d2 = Document(str(SRC))
    for para in d2.paragraphs:
        if "Anexo" in para.text or para.text.strip() == "Anexos":
            print(repr(para.text[:180]))
    joined = "\n".join(p.text for p in d2.paragraphs)
    for bad in ("Guión", "CREDENCIALES", "github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranzahttps"):
        print("check", bad, bad in joined)


if __name__ == "__main__":
    main()
