# -*- coding: utf-8 -*-
"""Application configuration."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parents[1]
ROOT = BASE_DIR.parents[1]

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/mdni")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

MODEL_PATH = Path(os.getenv("MODEL_PATH", str(BASE_DIR / "models" / "modelo_seleccionado.pkl")))

FALLBACK_XLSX = BASE_DIR / "data" / "datos_limpios_post_etl.xlsx"
ETL_OUTPUT_DIR = BASE_DIR / "data" / "salida"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

SECRET_KEY = os.getenv("SECRET_KEY", "cambiar-en-produccion-mdni-2026-rentas")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "480"))

_raw_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").strip()
if _raw_origins == "*":
    ALLOWED_ORIGINS = ["*"]
else:
    ALLOWED_ORIGINS = [o.strip() for o in _raw_origins.split(",") if o.strip()]

# Demo mode: auto = enable when PostgreSQL is unreachable
DEMO_MODE_ENV = os.getenv("DEMO_MODE", "auto").strip().lower()

# Optional free LLM (Groq). Without key, template personalization is used.
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant").strip()

ROLES = (
    "GERENTE_RENTAS",
    "FISCALIZACION",
    "RECAUDACION",
    "COACTIVO",
)


def demo_mode_enabled(db_connected: bool | None = None) -> bool:
    if DEMO_MODE_ENV in {"1", "true", "yes", "on"}:
        return True
    if DEMO_MODE_ENV in {"0", "false", "no", "off"}:
        return False
    if db_connected is None:
        return True
    return not db_connected
