# -*- coding: utf-8 -*-
"""Personalized cobranza messages: Groq LLM (optional) + varied safe templates."""
from __future__ import annotations

import json
import random
import urllib.error
import urllib.request
from typing import Any

from app.config import GROQ_API_KEY, GROQ_MODEL

TEMPLATES = {
    "ALTO": [
        (
            "Hola {nombre}, le contactamos de Atención Tributaria. Su caso en {zona} "
            "presenta riesgo alto de mora (deuda referencial S/ {deuda}). "
            "Regularice hoy por los canales oficiales. Responda SI_PAGO o AYUDA."
        ),
        (
            "{nombre}, aviso prioritario: en zona {zona} registramos una obligación pendiente "
            "aproximada de S/ {deuda}. Evite intereses adicionales regularizando esta semana. "
            "Responda SI_PAGO si ya canceló."
        ),
        (
            "Estimado/a {nombre}: priorizamos su atención por riesgo alto. Zona {zona}, "
            "monto referencial S/ {deuda}. Podemos orientarle: responda AYUDA. "
            "Mensaje académico de cobranza digital."
        ),
    ],
    "MEDIO": [
        (
            "Hola {nombre}, recordatorio amable de su obligación en {zona} "
            "(aprox. S/ {deuda}). Pagar a tiempo evita recargos. Responda SI_PAGO o CONSULTA."
        ),
        (
            "{nombre}, le escribimos desde Rentas. En {zona} mantiene un saldo referencial "
            "de S/ {deuda}. Si ya pagó, responda SI_PAGO para actualizar su estado."
        ),
        (
            "Buen día {nombre}. Seguimiento de cobranza digital: zona {zona}, "
            "deuda aproximada S/ {deuda}. Opciones de orientación: responda CONSULTA."
        ),
    ],
    "BAJO": [
        (
            "Hola {nombre}, gracias por su historial de pago. Recordatorio preventivo "
            "para {zona}. Ante dudas responda INFO."
        ),
        (
            "{nombre}, mensaje preventivo de Atención Tributaria (zona {zona}). "
            "Mantenga al día su obligación. Responda INFO si necesita orientación."
        ),
        (
            "Estimado/a {nombre}: canal preventivo de cobranza. Zona {zona}. "
            "Sin urgencia alta; responda INFO para consultas."
        ),
    ],
}

CANAL_PREF = {
    "ALTO": "whatsapp",
    "MEDIO": "sms",
    "BAJO": "email",
}


def _fmt(nombre: str, zona: str, deuda: float, nivel: str, variant: int | None = None) -> str:
    opciones = TEMPLATES.get(nivel.upper(), TEMPLATES["MEDIO"])
    if variant is None:
        variant = abs(hash(f"{nombre}|{zona}|{deuda}|{nivel}")) % len(opciones)
    plantilla = opciones[variant % len(opciones)]
    short = (nombre or "contribuyente").strip().split()[0].title()
    return plantilla.format(
        nombre=short,
        zona=zona or "su zona",
        deuda=f"{float(deuda or 0):,.2f}",
    )


def _groq_generate(nombre: str, zona: str, deuda: float, nivel: str, canal: str) -> str | None:
    if not GROQ_API_KEY:
        return None
    prompt = (
        "Eres un asistente de cobranza tributaria municipal ética y respetuosa. "
        "Redacta UN mensaje corto (máx 280 caracteres) en español peruano, sin amenazas, "
        "sin inventar montos distintos a los dados. "
        f"Canal: {canal}. Riesgo: {nivel}. Nombre: {nombre}. Zona: {zona}. "
        f"Deuda referencial S/ {deuda:.2f}. Incluye CTA suave (SI_PAGO o AYUDA)."
    )
    body = {
        "model": GROQ_MODEL,
        "temperature": 0.55,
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
    variant: int | None = None,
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
        texto = _fmt(nombre, zona, float(deuda or 0), nivel, variant=variant)
        provider = "template"
    return {
        "canal": canal_final,
        "nivel_riesgo": nivel,
        "mensaje": texto,
        "provider": provider,
        "llm_disponible": bool(GROQ_API_KEY),
    }
