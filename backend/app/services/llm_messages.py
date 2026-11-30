# -*- coding: utf-8 -*-
"""Personalized cobranza messages: Groq LLM (optional) + safe templates."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from app.config import GROQ_API_KEY, GROQ_MODEL

TEMPLATES = {
    "ALTO": (
        "Hola {nombre}, le escribimos de Atención Tributaria. Detectamos un riesgo alto "
        "de morosidad en su obligación (zona {zona}, deuda aprox. S/ {deuda}). "
        "Puede regularizar hoy por los canales oficiales y evitar intereses adicionales. "
        "Responda SI_PAGO si ya pagó o AYUDA para orientación. Mensaje informativo (demo académica)."
    ),
    "MEDIO": (
        "Hola {nombre}, recordatorio amable: mantiene una obligación pendiente "
        "(zona {zona}, deuda aprox. S/ {deuda}). Regularizar a tiempo protege su historial "
        "y evita recargos. Responda SI_PAGO o CONSULTA. Mensaje informativo (demo académica)."
    ),
    "BAJO": (
        "Hola {nombre}, gracias por mantener al día su cultura de pago. "
        "Le compartimos un recordatorio preventivo de su próxima obligación "
        "(zona {zona}). Ante consultas responda INFO. Mensaje informativo (demo académica)."
    ),
}

CANAL_PREF = {
    "ALTO": "whatsapp",
    "MEDIO": "sms",
    "BAJO": "email",
}


def _fmt(nombre: str, zona: str, deuda: float, nivel: str) -> str:
    plantilla = TEMPLATES.get(nivel.upper(), TEMPLATES["MEDIO"])
    return plantilla.format(
        nombre=(nombre or "contribuyente").split()[0].title(),
        zona=zona or "su zona",
        deuda=f"{float(deuda or 0):,.2f}",
    )


def _groq_generate(nombre: str, zona: str, deuda: float, nivel: str, canal: str) -> str | None:
    if not GROQ_API_KEY:
        return None
    prompt = (
        "Eres un asistente de cobranza tributaria municipal ética y respetuosa. "
        "Redacta UN mensaje corto (máx 280 caracteres) en español peruano, sin amenazas, "
        "sin inventar montos distintos a los dados, sin datos personales reales. "
        f"Canal: {canal}. Riesgo: {nivel}. Nombre: {nombre}. Zona: {zona}. "
        f"Deuda referencial S/ {deuda:.2f}. Incluye CTA suave (responder SI_PAGO o AYUDA). "
        "Indica al final que es demo académica."
    )
    body = {
        "model": GROQ_MODEL,
        "temperature": 0.4,
        "max_tokens": 220,
        "messages": [
            {"role": "system", "content": "Respondes solo con el texto del mensaje final."},
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        text = payload["choices"][0]["message"]["content"].strip()
        return text[:500] if text else None
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, KeyError, IndexError, json.JSONDecodeError):
        return None


def generate_message(
    *,
    nombre: str,
    zona: str,
    deuda: float,
    nivel_riesgo: str,
    canal: str | None = None,
    use_llm: bool = True,
) -> dict[str, Any]:
    nivel = (nivel_riesgo or "MEDIO").upper()
    if nivel not in TEMPLATES:
        nivel = "MEDIO"
    canal_final = (canal or CANAL_PREF[nivel]).lower()
    provider = "template"
    texto = None
    if use_llm:
        texto = _groq_generate(nombre, zona, float(deuda or 0), nivel, canal_final)
        if texto:
            provider = "groq"
    if not texto:
        texto = _fmt(nombre, zona, float(deuda or 0), nivel)
        provider = "template"
    return {
        "canal": canal_final,
        "nivel_riesgo": nivel,
        "mensaje": texto,
        "provider": provider,
        "llm_disponible": bool(GROQ_API_KEY),
    }
