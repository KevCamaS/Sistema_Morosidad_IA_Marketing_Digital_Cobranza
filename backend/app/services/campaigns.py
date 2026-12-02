# -*- coding: utf-8 -*-
"""Campaign engine: segment by risk/zone → personalize → measure (synthetic)."""
from __future__ import annotations

import json
import random
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import BASE_DIR
from app.services.llm_messages import generate_message

STORE_PATH = BASE_DIR / "data" / "campanas_store.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_store() -> dict[str, Any]:
    if not STORE_PATH.exists():
        return {"campanas": []}
    try:
        return json.loads(STORE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"campanas": []}


def _save_store(data: dict[str, Any]) -> None:
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STORE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


_NOMBRES_DEMO = [
    "María Quispe Rojas",
    "José Huamán Díaz",
    "Ana Torres Vega",
    "Luis Mendoza Salas",
    "Carmen Flores Ruiz",
    "Pedro Castillo Ramos",
    "Rosa Paredes León",
    "Miguel Vargas Soto",
    "Elena Ríos Chávez",
    "Jorge Aguilar Peña",
    "Lucía Benítez Cruz",
    "Andrés Salazar Núñez",
]


def _lookup_contribuyentes() -> dict[int, dict[str, Any]]:
    """Map contribuyente_id → datos desde Excel fallback (modo demo)."""
    try:
        from app.database import load_xlsx

        df_c, df_d = load_xlsx()
    except Exception:
        return {}
    deuda_map: dict[int, float] = {}
    if "contribuyente_id" in df_d.columns and "deuda_total" in df_d.columns:
        tmp = df_d.copy()
        tmp["contribuyente_id"] = tmp["contribuyente_id"].astype(int)
        deuda_map = (
            tmp.groupby("contribuyente_id")["deuda_total"]
            .sum()
            .astype(float)
            .to_dict()
        )
    out: dict[int, dict[str, Any]] = {}
    for _, r in df_c.iterrows():
        try:
            cid = int(r.get("id") or r.get("contribuyente_id"))
        except (TypeError, ValueError):
            continue
        nombre = str(r.get("nombre_contribuyente") or "").strip()
        out[cid] = {
            "nombre": nombre,
            "dni_ruc": str(r.get("dni_ruc") or ""),
            "zona": str(r.get("zona") or "SIN ZONA"),
            "deuda_total": float(deuda_map.get(cid, 0) or 0),
        }
    return out


def _prediction_rows() -> list[dict[str, Any]]:
    """Build segment universe from DB predictions or Excel fallback."""
    from app.database import fetch_predicciones

    lookup = _lookup_contribuyentes()
    page = fetch_predicciones(page=1, page_size=500)
    items = page.get("items") or []
    rows: list[dict[str, Any]] = []
    for i, it in enumerate(items):
        cid = it.get("contribuyente_id") or it.get("id")
        try:
            cid_int = int(cid) if cid is not None else i + 1
        except (TypeError, ValueError):
            cid_int = i + 1
        extra = lookup.get(cid_int, {})
        nombre = (
            it.get("contribuyente")
            or it.get("nombre_contribuyente")
            or extra.get("nombre")
            or ""
        ).strip()
        if not nombre or nombre.lower() in {"contribuyente", "nan", "none"}:
            nombre = _NOMBRES_DEMO[i % len(_NOMBRES_DEMO)]
        zona = it.get("zona") or extra.get("zona") or "SIN ZONA"
        if str(zona).strip().lower() in {"", "nan", "sin zona", "none"}:
            zona = extra.get("zona") or f"ZONA {(i % 6) + 1}"
        deuda = float(it.get("deuda_total") or it.get("deuda") or extra.get("deuda_total") or 0)
        if deuda <= 0:
            deuda = round(120 + (cid_int % 47) * 37.5, 2)
        rows.append(
            {
                "contribuyente_id": cid_int,
                "nombre": nombre,
                "dni_ruc": it.get("dni_ruc") or extra.get("dni_ruc") or "",
                "zona": str(zona),
                "nivel_riesgo": str(it.get("nivel_riesgo") or "MEDIO").upper(),
                "probabilidad": float(it.get("probabilidad") or 0),
                "deuda_total": deuda,
            }
        )
    return rows


def list_segments() -> dict[str, Any]:
    rows = _prediction_rows()
    by_risk: dict[str, int] = {"ALTO": 0, "MEDIO": 0, "BAJO": 0}
    by_zona: dict[str, int] = {}
    for r in rows:
        nivel = r["nivel_riesgo"] if r["nivel_riesgo"] in by_risk else "MEDIO"
        by_risk[nivel] += 1
        z = r["zona"]
        by_zona[z] = by_zona.get(z, 0) + 1
    mapa = [
        {"zona": z, "contribuyentes": n, "lat": None, "lng": None}
        for z, n in sorted(by_zona.items(), key=lambda x: -x[1])
    ]
    # Deterministic fake coords around Cañete for heatmap demo
    base_lat, base_lng = -13.077, -76.386
    for i, m in enumerate(mapa):
        m["lat"] = round(base_lat + (i % 5) * 0.012 - 0.02, 5)
        m["lng"] = round(base_lng + (i // 5) * 0.014 - 0.03, 5)
        m["intensidad"] = m["contribuyentes"]
    return {
        "total": len(rows),
        "por_riesgo": by_risk,
        "por_zona": mapa,
        "fuente": "predicciones",
    }


def _filter_rows(
    rows: list[dict[str, Any]],
    *,
    niveles: list[str] | None,
    zonas: list[str] | None,
    limit: int,
) -> list[dict[str, Any]]:
    out = rows
    if niveles:
        niv = {n.upper() for n in niveles}
        out = [r for r in out if r["nivel_riesgo"] in niv]
    if zonas:
        zs = {z.strip().upper() for z in zonas}
        out = [r for r in out if r["zona"].upper() in zs]
    out = sorted(out, key=lambda r: (-r["probabilidad"], -r["deuda_total"]))
    return out[: max(1, min(limit, 200))]


def create_campaign(
    *,
    nombre: str,
    niveles: list[str] | None = None,
    zonas: list[str] | None = None,
    canal: str | None = None,
    limit: int = 40,
    use_llm: bool = True,
    creado_por: str = "demo",
) -> dict[str, Any]:
    rows = _filter_rows(_prediction_rows(), niveles=niveles, zonas=zonas, limit=limit)
    if not rows:
        # Synthetic seed if predictions empty
        rows = [
            {
                "contribuyente_id": i,
                "nombre": f"Contribuyente Demo {i}",
                "dni_ruc": f"2000000{i:02d}",
                "zona": z,
                "nivel_riesgo": n,
                "probabilidad": p,
                "deuda_total": d,
            }
            for i, (z, n, p, d) in enumerate(
                [
                    ("CENTRO", "ALTO", 0.91, 1850.5),
                    ("SAN JOSE", "ALTO", 0.84, 920.0),
                    ("VILLA", "MEDIO", 0.55, 430.2),
                    ("PAMPA", "MEDIO", 0.48, 310.0),
                    ("CERRO AZUL", "BAJO", 0.18, 80.0),
                ],
                start=1,
            )
        ]

    destinatarios = []
    for idx, r in enumerate(rows):
        msg = generate_message(
            nombre=r["nombre"],
            zona=r["zona"],
            deuda=r["deuda_total"],
            nivel_riesgo=r["nivel_riesgo"],
            canal=canal,
            use_llm=use_llm,
            variant=idx,
        )
        # Synthetic engagement metrics (deterministic-ish by id)
        seed = int(r["contribuyente_id"] or 0) + len(r["nombre"]) + idx * 17
        rng = random.Random(seed)
        enviado = True
        abierto = rng.random() < (0.72 if r["nivel_riesgo"] == "ALTO" else 0.55)
        respondio = abierto and rng.random() < 0.35
        pago = respondio and rng.random() < 0.4
        destinatarios.append(
            {
                **r,
                **msg,
                "estado_envio": "ENVIADO" if enviado else "PENDIENTE",
                "abierto": abierto,
                "respondio": respondio,
                "pago_registrado": pago,
            }
        )

    campana = {
        "id": str(uuid.uuid4())[:8],
        "nombre": nombre.strip() or "Campaña cobranza IA",
        "creado_en": _now(),
        "creado_por": creado_por,
        "filtros": {"niveles": niveles or [], "zonas": zonas or [], "canal": canal, "limit": limit},
        "total_destinatarios": len(destinatarios),
        "destinatarios": destinatarios,
        "metricas": _metrics(destinatarios),
    }
    store = _load_store()
    store["campanas"].insert(0, campana)
    store["campanas"] = store["campanas"][:30]
    _save_store(store)
    return campana


def _metrics(destinatarios: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(destinatarios) or 1
    abiertos = sum(1 for d in destinatarios if d.get("abierto"))
    resp = sum(1 for d in destinatarios if d.get("respondio"))
    pagos = sum(1 for d in destinatarios if d.get("pago_registrado"))
    por_canal: dict[str, int] = {}
    por_riesgo: dict[str, int] = {}
    for d in destinatarios:
        por_canal[d.get("canal", "sms")] = por_canal.get(d.get("canal", "sms"), 0) + 1
        por_riesgo[d.get("nivel_riesgo", "MEDIO")] = por_riesgo.get(d.get("nivel_riesgo", "MEDIO"), 0) + 1
    return {
        "enviados": len(destinatarios),
        "abiertos": abiertos,
        "respondieron": resp,
        "pagos": pagos,
        "tasa_apertura_pct": round(abiertos / n * 100, 1),
        "tasa_respuesta_pct": round(resp / n * 100, 1),
        "tasa_conversion_pago_pct": round(pagos / n * 100, 1),
        "por_canal": por_canal,
        "por_riesgo": por_riesgo,
        "nota": "Métricas sintéticas de demostración académica",
    }


def list_campaigns() -> list[dict[str, Any]]:
    store = _load_store()
    return [
        {
            "id": c["id"],
            "nombre": c["nombre"],
            "creado_en": c["creado_en"],
            "creado_por": c.get("creado_por"),
            "total_destinatarios": c.get("total_destinatarios", 0),
            "metricas": c.get("metricas", {}),
            "filtros": c.get("filtros", {}),
        }
        for c in store.get("campanas", [])
    ]


def get_campaign(campana_id: str) -> dict[str, Any] | None:
    for c in _load_store().get("campanas", []):
        if c["id"] == campana_id:
            return c
    return None
