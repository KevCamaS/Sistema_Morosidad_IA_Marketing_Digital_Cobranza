# -*- coding: utf-8 -*-
"""Generate figures for feria DOC/PPT from real demo metrics."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)


def box(ax, x, y, w, h, text, fc="#E8F4FC", ec="#0B6E99", fs=8.5):
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=1.5,
        edgecolor=ec,
        facecolor=fc,
    )
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#123")


def main():
    # Fig 1 flujo
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title(
        "Figura 1. Flujo end-to-end del sistema (ETL → ML → Dashboard → Campañas)",
        fontsize=11,
        pad=8,
    )
    steps = [
        (0.3, 1.5, 1.7, 1.2, "1. Excel\nsintético\n(carga web)"),
        (2.3, 1.5, 1.7, 1.2, "2. ETL\nPandas\nvalidación"),
        (4.3, 1.5, 1.7, 1.2, "3. Persistencia\nPostgreSQL\no Excel demo"),
        (6.3, 1.5, 1.7, 1.2, "4. Modelo ML\nRandom Forest\nriesgo A/M/B"),
        (8.3, 1.5, 2.3, 1.2, "5. Campañas IA\nsegmentar → mensaje\n→ medir KPI"),
    ]
    for s in steps:
        box(ax, *s)
    for i in range(len(steps) - 1):
        x0 = steps[i][0] + steps[i][2]
        x1 = steps[i + 1][0]
        ax.annotate(
            "",
            xy=(x1, 2.1),
            xytext=(x0, 2.1),
            arrowprops=dict(arrowstyle="->", color="#0B6E99", lw=1.6),
        )
    box(
        ax,
        3.5,
        0.25,
        4,
        0.85,
        "Dashboard ECharts: KPIs · zonas · tendencias · mapa demo",
        fc="#FFF6E8",
        ec="#C97800",
    )
    ax.annotate(
        "",
        xy=(5.5, 1.1),
        xytext=(5.5, 1.5),
        arrowprops=dict(arrowstyle="->", color="#C97800", lw=1.4),
    )
    fig.tight_layout()
    fig.savefig(OUT / "fig01_flujo_sistema.png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close()

    # Fig 2 actores
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.5)
    ax.axis("off")
    ax.set_title("Figura 2. Actores / roles del sistema y módulos visibles", fontsize=11, pad=8)
    roles = [
        (0.4, 2.6, 2.1, 1.4, "Gerente Rentas\nDashboard, Predicciones,\nCampañas, Carga Excel,\nContribuyentes, Admin"),
        (2.8, 2.6, 2.1, 1.4, "Fiscalización\nDashboard, Predicciones,\nCampañas,\nContribuyentes"),
        (5.2, 2.6, 2.1, 1.4, "Recaudación\nDashboard, Campañas,\nContribuyentes"),
        (7.6, 2.6, 2.0, 1.4, "Coactivo\nDashboard,\nPredicciones\n(alto riesgo)"),
    ]
    for r in roles:
        box(ax, *r, fc="#F0F7F4", ec="#2D6A4F")
    box(
        ax,
        2.5,
        0.4,
        5,
        1.5,
        "Autenticación JWT · login demo (sin Postgres) o usuarios en BD\nAPI FastAPI :8000 · Frontend React :5173",
        fc="#F5F5F5",
        ec="#555",
    )
    fig.tight_layout()
    fig.savefig(OUT / "fig02_actores_roles.png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close()

    # Fig 3 arquitectura
    fig, ax = plt.subplots(figsize=(9.5, 5))
    ax.set_xlim(0, 9.5)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("Figura 3. Arquitectura en capas del prototipo", fontsize=11, pad=8)
    layers = [
        (0.8, 3.7, 7.9, 0.9, "Presentación — React 18 + Vite + Tailwind + ECharts", "#E8F4FC"),
        (
            0.8,
            2.6,
            7.9,
            0.9,
            "API REST — FastAPI · JWT · auth, dashboard, predicciones, campañas, upload",
            "#EAF7EA",
        ),
        (
            0.8,
            1.5,
            7.9,
            0.9,
            "Servicios — ETL · ML (.pkl) · campañas · Groq opcional / plantillas",
            "#FFF6E8",
        ),
        (
            0.8,
            0.4,
            7.9,
            0.9,
            "Datos — esquema mdni (PostgreSQL) o Excel fallback + JSON de campañas",
            "#F5F0FA",
        ),
    ]
    for x, y, w, h, t, c in layers:
        box(ax, x, y, w, h, t, fc=c, ec="#444")
    fig.tight_layout()
    fig.savefig(OUT / "fig03_arquitectura.png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close()

    # Fig 4 embudo
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("Figura 4. Embudo del módulo Campañas IA", fontsize=11, pad=8)
    funnel = [
        (1.5, 3.2, 5, 0.7, "Segmento por riesgo ML + zona", "#E85D04"),
        (2.0, 2.3, 4, 0.7, "Mensaje personalizado (plantilla / Groq)", "#C9A227"),
        (2.5, 1.4, 3, 0.7, "Envío simulado (WhatsApp / SMS / email)", "#00A8E8"),
        (3.0, 0.5, 2, 0.7, "KPI: apertura · respuesta · pago demo", "#2D6A4F"),
    ]
    for x, y, w, h, t, c in funnel:
        p = FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.06",
            linewidth=0,
            facecolor=c,
            alpha=0.85,
        )
        ax.add_patch(p)
        ax.text(
            x + w / 2,
            y + h / 2,
            t,
            ha="center",
            va="center",
            fontsize=8.5,
            color="white",
            fontweight="bold",
        )
    fig.tight_layout()
    fig.savefig(OUT / "fig04_embudo_campanas.png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close()

    # Fig 5 resultados reales del smoke test del proyecto
    fig, ax = plt.subplots(figsize=(7.5, 4))
    labels = ["ALTO", "MEDIO", "BAJO"]
    vals = [5128, 3, 506]
    colors = ["#E85D04", "#C9A227", "#2D6A4F"]
    bars = ax.bar(labels, vals, color=colors)
    ax.set_ylabel("Contribuyentes (demo)")
    ax.set_title(
        "Figura 5. Distribución de riesgo ML (demostración)\n"
        "5 637 predicciones sobre padrón limpio · tasa morosidad KPI ≈ 90,95 %"
    )
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 40, f"{v:,}".replace(",", " "), ha="center", fontsize=9)
    ax.set_ylim(0, max(vals) * 1.15)
    fig.tight_layout()
    fig.savefig(OUT / "fig05_resultados_riesgo.png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close()

    print("OK", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
