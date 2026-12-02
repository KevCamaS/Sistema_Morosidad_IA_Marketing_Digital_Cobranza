# -*- coding: utf-8 -*-
"""MDNI morosidad prediction API."""
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS, DATABASE_URL, FALLBACK_XLSX, MODEL_PATH
from app.database import ensure_audit_table, use_database
from app.services.predictions import ensure_predictions_if_needed
from app.routers import auth, campanas, cargas, contribuyentes, dashboard, guias, predicciones, upload, usuarios


def _warmup_predictions() -> None:
    try:
        ensure_predictions_if_needed()
    except Exception:
        pass


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        ensure_audit_table()
    except Exception:
        pass
    threading.Thread(target=_warmup_predictions, daemon=True).start()
    yield


app = FastAPI(
    title="Morosidad + IA Marketing Digital de Cobranza",
    description="API REST académica — predicción de morosidad + campañas de cobranza con IA",
    version="2.1.0",
    lifespan=lifespan,
)

_cors_wildcard = ALLOWED_ORIGINS == ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if _cors_wildcard else ALLOWED_ORIGINS,
    # JWT va en header Authorization; no hace falta cookies cross-site
    allow_credentials=not _cors_wildcard,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(contribuyentes.router)
app.include_router(predicciones.router)
app.include_router(campanas.router)
app.include_router(upload.router)
app.include_router(cargas.router)
app.include_router(usuarios.router)
app.include_router(guias.router)


@app.get("/api/health")
def health_check():
    from app.config import GROQ_API_KEY, demo_mode_enabled

    db_ok = use_database()
    return {
        "status": "ok",
        "database": "connected" if db_ok else "fallback_xlsx",
        "database_url": DATABASE_URL.split("@")[-1] if "@" in DATABASE_URL else "configured",
        "fallback_xlsx_exists": FALLBACK_XLSX.exists(),
        "model_exists": MODEL_PATH.exists(),
        "demo_mode": demo_mode_enabled(db_ok),
        "llm_groq": bool(GROQ_API_KEY),
        "version": "2.1.0",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
