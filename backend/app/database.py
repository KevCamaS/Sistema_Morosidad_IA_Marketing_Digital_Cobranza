# -*- coding: utf-8 -*-
"""SQLAlchemy setup, models, and data access with Excel fallback."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Generator

import math

import pandas as pd
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Integer,
    Numeric,
    String,
    Text,
    case,
    create_engine,
    func,
    text,
)
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.config import DATABASE_URL, FALLBACK_XLSX

Base = declarative_base()

_engine = None
_SessionLocal = None
_db_available: bool | None = None
_xlsx_cache: dict[str, pd.DataFrame] | None = None
_memory_predictions: list[dict[str, Any]] = []
_memory_historial_cargas: list[dict[str, Any]] = []


class Contribuyente(Base):
    __tablename__ = "contribuyentes"
    __table_args__ = {"schema": "mdni"}

    id = Column(Integer, primary_key=True)
    dni_ruc = Column(String(15))
    nombre_contribuyente = Column(String(255), nullable=False)
    tipo_contribuyente = Column(String(20), nullable=False)
    zona = Column(String(100))
    direccion = Column(String(255))
    tipo_predio = Column(String(20), nullable=False)
    valor_autoavaluo = Column(Numeric(12, 2), nullable=False)
    n_predios = Column(Integer, nullable=False, default=1)
    telefono = Column(String(20))
    origen_datos = Column(String(10), nullable=False, default="OFICIAL")
    tiene_deuda = Column(Boolean, nullable=False, default=False)


class DeudaTributaria(Base):
    __tablename__ = "deuda_tributaria"
    __table_args__ = {"schema": "mdni"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    contribuyente_id = Column(Integer, nullable=False)
    anio_tributario = Column(Integer, nullable=False, default=2025)
    impuesto_predial = Column(Numeric(10, 2), nullable=False, default=0)
    arbitrios = Column(Numeric(10, 2), nullable=False, default=0)
    total_obligacion = Column(Numeric(10, 2), nullable=False, default=0)
    estado_pago = Column(String(20), nullable=False)
    monto_pagado = Column(Numeric(10, 2), nullable=False, default=0)
    deuda_pendiente = Column(Numeric(10, 2), nullable=False, default=0)
    interes_mora = Column(Numeric(10, 2), nullable=False, default=0)
    deuda_total = Column(Numeric(10, 2), nullable=False, default=0)
    fecha_pago = Column(Date)
    n_notificaciones = Column(Integer, nullable=False, default=0)
    es_moroso = Column(String(2), nullable=False)


class PrediccionMorosidad(Base):
    __tablename__ = "predicciones_morosidad"
    __table_args__ = {"schema": "mdni"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    contribuyente_id = Column(Integer, nullable=False)
    probabilidad = Column(Numeric(5, 4), nullable=False)
    nivel_riesgo = Column(String(10), nullable=False)
    modelo_version = Column(String(50), nullable=False)
    fecha_prediccion = Column(DateTime, nullable=False, default=datetime.utcnow)


class Usuario(Base):
    __tablename__ = "usuarios"
    __table_args__ = {"schema": "mdni"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    nombre_completo = Column(String(150), nullable=False)
    rol = Column(String(30), nullable=False, default="RECAUDACION")
    activo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class HistorialAcceso(Base):
    __tablename__ = "historial_accesos"
    __table_args__ = {"schema": "mdni"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, nullable=True)
    username = Column(String(50), nullable=False)
    nombre_completo = Column(String(150), nullable=True)
    rol = Column(String(30), nullable=True)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    exito = Column(Boolean, nullable=False, default=True)
    evento = Column(String(20), nullable=False, default="ENTRADA")
    fecha_acceso = Column(DateTime, nullable=False, default=datetime.utcnow)


class HistorialCarga(Base):
    __tablename__ = "historial_cargas"
    __table_args__ = {"schema": "mdni"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre_archivo = Column(String(255), nullable=False)
    fecha_carga = Column(DateTime, nullable=False, default=datetime.utcnow)
    usuario = Column(String(100), nullable=False)
    filas_contrib = Column(Integer, nullable=False, default=0)
    filas_deuda = Column(Integer, nullable=False, default=0)
    filas_ok = Column(Integer, nullable=False, default=0)
    filas_error = Column(Integer, nullable=False, default=0)
    warnings = Column(Integer, nullable=False, default=0)
    estado = Column(String(30), nullable=False, default="COMPLETADO")
    mensaje = Column(Text, nullable=True)


def _try_connect() -> bool:
    global _engine, _SessionLocal, _db_available
    if _db_available is not None:
        return _db_available
    try:
        connect_args = {}
        if DATABASE_URL.startswith("postgresql"):
            connect_args = {"connect_timeout": 2}
        _engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
        with _engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
        _db_available = True
    except Exception:
        _engine = None
        _SessionLocal = None
        _db_available = False
    return _db_available


def use_database() -> bool:
    return _try_connect()


def ensure_audit_table() -> None:
    if not use_database() or _engine is None:
        return
    with _engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS mdni"))
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS mdni.historial_accesos (
                    id SERIAL PRIMARY KEY,
                    usuario_id INTEGER,
                    username VARCHAR(50) NOT NULL,
                    nombre_completo VARCHAR(150),
                    rol VARCHAR(30),
                    ip_address VARCHAR(45),
                    user_agent VARCHAR(500),
                    exito BOOLEAN NOT NULL DEFAULT TRUE,
                    evento VARCHAR(20) NOT NULL DEFAULT 'ENTRADA',
                    fecha_acceso TIMESTAMP NOT NULL DEFAULT NOW()
                )
                """
            )
        )
        has_usuarios = conn.execute(
            text(
                """
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.tables
                    WHERE table_schema = 'mdni' AND table_name = 'usuarios'
                )
                """
            )
        ).scalar()
        if has_usuarios:
            conn.execute(text("ALTER TABLE mdni.usuarios DROP CONSTRAINT IF EXISTS usuarios_rol_check"))
        conn.execute(
            text(
                "ALTER TABLE mdni.historial_accesos "
                "ADD COLUMN IF NOT EXISTS evento VARCHAR(20) NOT NULL DEFAULT 'ENTRADA'"
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS mdni.historial_cargas (
                    id SERIAL PRIMARY KEY,
                    nombre_archivo VARCHAR(255) NOT NULL,
                    fecha_carga TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    usuario VARCHAR(100) NOT NULL,
                    filas_contrib INTEGER NOT NULL DEFAULT 0,
                    filas_deuda INTEGER NOT NULL DEFAULT 0,
                    filas_ok INTEGER NOT NULL DEFAULT 0,
                    filas_error INTEGER NOT NULL DEFAULT 0,
                    warnings INTEGER NOT NULL DEFAULT 0,
                    estado VARCHAR(30) NOT NULL DEFAULT 'COMPLETADO',
                    mensaje TEXT
                )
                """
            )
        )


def log_access(
    db: Session,
    *,
    username: str,
    exito: bool,
    usuario: Usuario | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
    evento: str | None = None,
) -> None:
    if evento is None:
        evento = "FALLO" if not exito else "ENTRADA"
    db.add(
        HistorialAcceso(
            usuario_id=usuario.id if usuario else None,
            username=username,
            nombre_completo=usuario.nombre_completo if usuario else None,
            rol=usuario.rol if usuario else None,
            ip_address=ip_address,
            user_agent=(user_agent or "")[:500] or None,
            exito=exito,
            evento=evento,
        )
    )
    db.commit()


def get_db() -> Generator[Session | None, None, None]:
    if not use_database():
        yield None
        return
    db = _SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session() -> Generator[Session, None, None]:
    from fastapi import HTTPException

    if not use_database():
        raise HTTPException(status_code=503, detail="Base de datos no disponible")
    db = _SessionLocal()
    try:
        yield db
    finally:
        db.close()


def invalidate_xlsx_cache() -> None:
    global _xlsx_cache
    _xlsx_cache = None


def load_etl_dataframes(df_c: pd.DataFrame, df_d: pd.DataFrame) -> dict[str, int]:
    """Reemplaza contribuyentes y deuda en PostgreSQL con datos limpios del ETL."""
    if not use_database() or _engine is None:
        raise RuntimeError("Base de datos no disponible")

    cols_c = [
        "id", "dni_ruc", "nombre_contribuyente", "tipo_contribuyente", "zona",
        "direccion", "tipo_predio", "valor_autoavaluo", "n_predios", "telefono",
        "origen_datos", "tiene_deuda",
    ]
    cols_d = [
        "contribuyente_id", "anio_tributario", "impuesto_predial", "arbitrios",
        "total_obligacion", "estado_pago", "monto_pagado", "deuda_pendiente",
        "interes_mora", "deuda_total", "fecha_pago", "n_notificaciones", "es_moroso",
    ]

    df_c_db = df_c.copy()
    df_d_db = df_d.copy()
    if "id_contrib" in df_d_db.columns and "contribuyente_id" not in df_d_db.columns:
        df_d_db = df_d_db.rename(columns={"id_contrib": "contribuyente_id"})
    if "anio" in df_d_db.columns and "anio_tributario" not in df_d_db.columns:
        df_d_db = df_d_db.rename(columns={"anio": "anio_tributario"})

    df_c_db = df_c_db[[c for c in cols_c if c in df_c_db.columns]]
    df_d_db = df_d_db[[c for c in cols_d if c in df_d_db.columns]]

    if "tiene_deuda" in df_c_db.columns:
        df_c_db["tiene_deuda"] = df_c_db["tiene_deuda"].astype(bool)

    try:
        from etl.transform import _norm_estado_pago, _norm_tipo_contribuyente, _norm_tipo_predio

        if "tipo_contribuyente" in df_c_db.columns:
            df_c_db["tipo_contribuyente"] = df_c_db["tipo_contribuyente"].apply(_norm_tipo_contribuyente)
        if "tipo_predio" in df_c_db.columns:
            df_c_db["tipo_predio"] = df_c_db["tipo_predio"].apply(_norm_tipo_predio)
        if "estado_pago" in df_d_db.columns:
            df_d_db["estado_pago"] = df_d_db["estado_pago"].apply(_norm_estado_pago)
    except ImportError:
        pass
    if "fecha_pago" in df_d_db.columns:
        df_d_db["fecha_pago"] = pd.to_datetime(df_d_db["fecha_pago"], errors="coerce")
        df_d_db["fecha_pago"] = df_d_db["fecha_pago"].dt.date
        df_d_db["fecha_pago"] = df_d_db["fecha_pago"].where(df_d_db["fecha_pago"].notna(), None)

    # Un solo INSERT: chunksize en transacción SQLAlchemy revierte archivos grandes.
    with _engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE mdni.predicciones_morosidad RESTART IDENTITY"))
        conn.execute(
            text("TRUNCATE TABLE mdni.deuda_tributaria, mdni.contribuyentes RESTART IDENTITY CASCADE")
        )
        df_c_db.to_sql("contribuyentes", conn, schema="mdni", if_exists="append", index=False)
        df_d_db.to_sql("deuda_tributaria", conn, schema="mdni", if_exists="append", index=False)
        n_c = conn.execute(text("SELECT COUNT(*) FROM mdni.contribuyentes")).scalar() or 0
        n_d = conn.execute(text("SELECT COUNT(*) FROM mdni.deuda_tributaria")).scalar() or 0

    if int(n_c) == 0:
        raise RuntimeError("La carga a PostgreSQL no insertó contribuyentes")

    invalidate_xlsx_cache()
    return {"estado": "OK", "contribuyentes": int(n_c), "deuda": int(n_d)}


def load_xlsx() -> tuple[pd.DataFrame, pd.DataFrame]:
    global _xlsx_cache
    if _xlsx_cache is None:
        if not FALLBACK_XLSX.exists():
            raise FileNotFoundError(f"No se encontro archivo fallback: {FALLBACK_XLSX}")
        df_c = pd.read_excel(FALLBACK_XLSX, sheet_name="contribuyentes")
        df_d = pd.read_excel(FALLBACK_XLSX, sheet_name="deuda_tributaria")
        _xlsx_cache = {"contribuyentes": df_c, "deuda": df_d}
    return _xlsx_cache["contribuyentes"], _xlsx_cache["deuda"]


def _serialize(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, bool):
        return value
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    return value


def contribuyente_to_dict(row: Any) -> dict[str, Any]:
    if isinstance(row, dict):
        data = row
    elif isinstance(row, pd.Series):
        data = row.to_dict()
    else:
        data = {
            "id": row.id,
            "dni_ruc": row.dni_ruc,
            "nombre_contribuyente": row.nombre_contribuyente,
            "tipo_contribuyente": row.tipo_contribuyente,
            "zona": row.zona,
            "direccion": row.direccion,
            "tipo_predio": row.tipo_predio,
            "valor_autoavaluo": row.valor_autoavaluo,
            "n_predios": row.n_predios,
            "telefono": row.telefono,
            "origen_datos": row.origen_datos,
            "tiene_deuda": row.tiene_deuda,
        }
    return {k: _serialize(v) for k, v in data.items()}


def fetch_contribuyentes(page: int = 1, page_size: int = 50) -> dict[str, Any]:
    offset = (page - 1) * page_size
    if use_database():
        db = _SessionLocal()
        try:
            total = db.query(func.count(Contribuyente.id)).scalar() or 0
            rows = (
                db.query(Contribuyente)
                .order_by(Contribuyente.id)
                .offset(offset)
                .limit(page_size)
                .all()
            )
            items = [contribuyente_to_dict(r) for r in rows]
        finally:
            db.close()
    else:
        df_c, _ = load_xlsx()
        total = len(df_c)
        slice_df = df_c.iloc[offset : offset + page_size]
        items = [contribuyente_to_dict(r) for _, r in slice_df.iterrows()]
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": max(1, (total + page_size - 1) // page_size),
        "source": "postgresql" if use_database() else "xlsx",
    }


def fetch_kpis(zona: str | None = None, tipo_contribuyente: str | None = None) -> dict[str, Any]:
    zona_filter = zona.strip() if zona and zona.strip() else None
    tipo_filter = tipo_contribuyente.strip() if tipo_contribuyente and tipo_contribuyente.strip() else None

    if use_database():
        db = _SessionLocal()
        try:
            base_c = db.query(Contribuyente)
            if zona_filter:
                base_c = base_c.filter(Contribuyente.zona == zona_filter)
            if tipo_filter:
                base_c = base_c.filter(Contribuyente.tipo_contribuyente == tipo_filter)

            contrib_ids = [r.id for r in base_c.with_entities(Contribuyente.id).all()]
            total_contrib = len(contrib_ids)

            deuda_q = db.query(DeudaTributaria)
            if contrib_ids:
                deuda_q = deuda_q.filter(DeudaTributaria.contribuyente_id.in_(contrib_ids))
            else:
                deuda_q = deuda_q.filter(DeudaTributaria.id == -1)

            total_deuda = deuda_q.count()
            morosos = deuda_q.filter(DeudaTributaria.es_moroso == "SI").count()
            tasa = round(morosos / total_deuda * 100, 2) if total_deuda else 0.0

            zona_rows = (
                db.query(
                    Contribuyente.zona,
                    func.count(func.distinct(Contribuyente.id)),
                    func.sum(case((DeudaTributaria.es_moroso == "SI", 1), else_=0)),
                )
                .join(DeudaTributaria, DeudaTributaria.contribuyente_id == Contribuyente.id)
            )
            if tipo_filter:
                zona_rows = zona_rows.filter(Contribuyente.tipo_contribuyente == tipo_filter)
            if zona_filter:
                zona_rows = zona_rows.filter(Contribuyente.zona == zona_filter)
            zona_rows = zona_rows.group_by(Contribuyente.zona).all()
            por_zona = [
                {
                    "zona": z or "SIN ZONA",
                    "contribuyentes": int(cnt),
                    "morosos": int(mor or 0),
                    "tasa_morosidad_pct": round((mor or 0) / cnt * 100, 2) if cnt else 0.0,
                }
                for z, cnt, mor in zona_rows
            ]

            tipo_rows = (
                db.query(
                    Contribuyente.tipo_contribuyente,
                    func.count(func.distinct(Contribuyente.id)),
                    func.sum(case((DeudaTributaria.es_moroso == "SI", 1), else_=0)),
                )
                .join(DeudaTributaria, DeudaTributaria.contribuyente_id == Contribuyente.id)
            )
            if zona_filter:
                tipo_rows = tipo_rows.filter(Contribuyente.zona == zona_filter)
            if tipo_filter:
                tipo_rows = tipo_rows.filter(Contribuyente.tipo_contribuyente == tipo_filter)
            tipo_rows = tipo_rows.group_by(Contribuyente.tipo_contribuyente).all()
            por_tipo = [
                {
                    "tipo": t or "SIN TIPO",
                    "contribuyentes": int(cnt),
                    "morosos": int(mor or 0),
                    "tasa_morosidad_pct": round((mor or 0) / cnt * 100, 2) if cnt else 0.0,
                }
                for t, cnt, mor in tipo_rows
            ]

            tend_q = db.query(
                func.to_char(DeudaTributaria.fecha_pago, "YYYY-MM").label("periodo"),
                func.count(DeudaTributaria.id),
                func.sum(case((DeudaTributaria.es_moroso == "SI", 1), else_=0)),
            ).filter(DeudaTributaria.fecha_pago.isnot(None))
            if contrib_ids:
                tend_q = tend_q.filter(DeudaTributaria.contribuyente_id.in_(contrib_ids))
            tend_rows = (
                tend_q.group_by(func.to_char(DeudaTributaria.fecha_pago, "YYYY-MM"))
                .order_by(func.to_char(DeudaTributaria.fecha_pago, "YYYY-MM"))
                .limit(24)
                .all()
            )
            tendencias_mensuales = [
                {
                    "periodo": str(periodo),
                    "registros": int(total),
                    "morosos": int(mor or 0),
                    "tasa_morosidad_pct": round((mor or 0) / total * 100, 2) if total else 0.0,
                }
                for periodo, total, mor in tend_rows
            ]

            if not tendencias_mensuales:
                tendencias_mensuales = [
                    {
                        "periodo": str(datetime.utcnow().strftime("%Y-%m")),
                        "registros": total_deuda,
                        "morosos": morosos,
                        "tasa_morosidad_pct": tasa,
                    }
                ]

            zonas_disponibles = sorted(
                {str(z[0]) for z in db.query(Contribuyente.zona).distinct().all() if z[0]}
            )
            tipos_disponibles = sorted(
                {str(t[0]) for t in db.query(Contribuyente.tipo_contribuyente).distinct().all() if t[0]}
            )
        finally:
            db.close()
    else:
        df_c, df_d = load_xlsx()
        if zona_filter:
            df_c = df_c[df_c["zona"] == zona_filter]
        if tipo_filter:
            df_c = df_c[df_c["tipo_contribuyente"] == tipo_filter]
        ids = set(df_c["id"].tolist())
        df_d = df_d[df_d["contribuyente_id"].isin(ids)]

        total_contrib = len(df_c)
        total_deuda = len(df_d)
        morosos = int((df_d["es_moroso"].astype(str).str.upper() == "SI").sum())
        tasa = round(morosos / total_deuda * 100, 2) if total_deuda else 0.0
        merged = df_d.merge(df_c[["id", "zona", "tipo_contribuyente"]], left_on="contribuyente_id", right_on="id")
        merged["es_moroso_flag"] = merged["es_moroso"].astype(str).str.upper() == "SI"

        grouped_z = merged.groupby("zona", dropna=False).agg(
            contribuyentes=("contribuyente_id", "nunique"),
            morosos=("es_moroso_flag", "sum"),
        ).reset_index()
        por_zona = [
            {
                "zona": str(r["zona"]) if pd.notna(r["zona"]) else "SIN ZONA",
                "contribuyentes": int(r["contribuyentes"]),
                "morosos": int(r["morosos"]),
                "tasa_morosidad_pct": round(r["morosos"] / r["contribuyentes"] * 100, 2)
                if r["contribuyentes"]
                else 0.0,
            }
            for _, r in grouped_z.iterrows()
        ]

        grouped_t = merged.groupby("tipo_contribuyente", dropna=False).agg(
            contribuyentes=("contribuyente_id", "nunique"),
            morosos=("es_moroso_flag", "sum"),
        ).reset_index()
        por_tipo = [
            {
                "tipo": str(r["tipo_contribuyente"]) if pd.notna(r["tipo_contribuyente"]) else "SIN TIPO",
                "contribuyentes": int(r["contribuyentes"]),
                "morosos": int(r["morosos"]),
                "tasa_morosidad_pct": round(r["morosos"] / r["contribuyentes"] * 100, 2)
                if r["contribuyentes"]
                else 0.0,
            }
            for _, r in grouped_t.iterrows()
        ]

        tendencias_mensuales = []
        if "fecha_pago" in df_d.columns:
            df_t = df_d.copy()
            df_t["fecha_pago"] = pd.to_datetime(df_t["fecha_pago"], errors="coerce")
            df_t = df_t.dropna(subset=["fecha_pago"])
            if len(df_t):
                df_t["periodo"] = df_t["fecha_pago"].dt.strftime("%Y-%m")
                df_t["es_moroso_flag"] = df_t["es_moroso"].astype(str).str.upper() == "SI"
                g = df_t.groupby("periodo").agg(
                    registros=("contribuyente_id", "count"),
                    morosos=("es_moroso_flag", "sum"),
                ).reset_index()
                tendencias_mensuales = [
                    {
                        "periodo": str(r["periodo"]),
                        "registros": int(r["registros"]),
                        "morosos": int(r["morosos"]),
                        "tasa_morosidad_pct": round(r["morosos"] / r["registros"] * 100, 2)
                        if r["registros"]
                        else 0.0,
                    }
                    for _, r in g.iterrows()
                ]
        if not tendencias_mensuales:
            tendencias_mensuales = [
                {
                    "periodo": datetime.utcnow().strftime("%Y-%m"),
                    "registros": total_deuda,
                    "morosos": morosos,
                    "tasa_morosidad_pct": tasa,
                }
            ]

        df_c_full, _ = load_xlsx()
        zonas_disponibles = sorted({str(z) for z in df_c_full["zona"].dropna().unique()})
        tipos_disponibles = sorted({str(t) for t in df_c_full["tipo_contribuyente"].dropna().unique()})

    return {
        "total_contribuyentes": total_contrib,
        "total_registros_deuda": total_deuda,
        "total_morosos": morosos,
        "tasa_morosidad_pct": tasa,
        "por_zona": por_zona,
        "por_tipo": por_tipo,
        "tendencias_mensuales": tendencias_mensuales,
        "zonas_disponibles": zonas_disponibles,
        "tipos_disponibles": tipos_disponibles,
        "filtros_activos": {"zona": zona_filter, "tipo_contribuyente": tipo_filter},
        "source": "postgresql" if use_database() else "xlsx",
    }


def fetch_merged_features() -> pd.DataFrame:
    if use_database():
        db = _SessionLocal()
        try:
            q_c = db.query(Contribuyente).all()
            q_d = db.query(DeudaTributaria).all()
            df_c = pd.DataFrame(
                [
                    {
                        "id": r.id,
                        "nombre_contribuyente": r.nombre_contribuyente,
                        "dni_ruc": r.dni_ruc,
                        "tipo_contribuyente": r.tipo_contribuyente,
                        "zona": r.zona,
                        "tipo_predio": r.tipo_predio,
                        "valor_autoavaluo": float(r.valor_autoavaluo),
                        "n_predios": r.n_predios,
                        "origen_datos": r.origen_datos,
                        "telefono": r.telefono,
                    }
                    for r in q_c
                ]
            )
            df_d = pd.DataFrame(
                [
                    {
                        "contribuyente_id": r.contribuyente_id,
                        "impuesto_predial": float(r.impuesto_predial),
                        "arbitrios": float(r.arbitrios),
                        "total_obligacion": float(r.total_obligacion),
                        "estado_pago": r.estado_pago,
                        "monto_pagado": float(r.monto_pagado),
                        "deuda_pendiente": float(r.deuda_pendiente),
                        "interes_mora": float(r.interes_mora),
                        "deuda_total": float(r.deuda_total),
                        "n_notificaciones": r.n_notificaciones,
                        "es_moroso": r.es_moroso,
                    }
                    for r in q_d
                ]
            )
        finally:
            db.close()
    else:
        df_c, df_d = load_xlsx()
    cols_c = [
        "id",
        "tipo_contribuyente",
        "zona",
        "tipo_predio",
        "valor_autoavaluo",
        "n_predios",
        "origen_datos",
        "telefono",
    ]
    for optional in ("nombre_contribuyente", "dni_ruc"):
        if optional in df_c.columns:
            cols_c.append(optional)
    df = df_d.merge(
        df_c[[c for c in cols_c if c in df_c.columns]],
        left_on="contribuyente_id",
        right_on="id",
        how="left",
    )
    return df.drop(columns=["id"], errors="ignore")


def save_predictions(records: list[dict[str, Any]], modelo_version: str) -> list[dict[str, Any]]:
    global _memory_predictions
    saved: list[dict[str, Any]] = []
    now = datetime.utcnow()

    if use_database():
        db = _SessionLocal()
        try:
            db.query(PrediccionMorosidad).delete()
            for rec in records:
                row = PrediccionMorosidad(
                    contribuyente_id=rec["contribuyente_id"],
                    probabilidad=rec["probabilidad"],
                    nivel_riesgo=rec["nivel_riesgo"],
                    modelo_version=modelo_version,
                    fecha_prediccion=now,
                )
                db.add(row)
            db.commit()
            rows = (
                db.query(PrediccionMorosidad)
                .order_by(PrediccionMorosidad.id.desc())
                .limit(len(records))
                .all()
            )
            for row in reversed(rows):
                saved.append(
                    {
                        "id": row.id,
                        "contribuyente_id": row.contribuyente_id,
                        "probabilidad": float(row.probabilidad),
                        "nivel_riesgo": row.nivel_riesgo,
                        "modelo_version": row.modelo_version,
                        "fecha_prediccion": row.fecha_prediccion.isoformat(),
                    }
                )
        finally:
            db.close()
    else:
        _memory_predictions.clear()
        start_id = 1
        for i, rec in enumerate(records):
            item = {
                "id": start_id + i,
                "contribuyente_id": rec["contribuyente_id"],
                "probabilidad": rec["probabilidad"],
                "nivel_riesgo": rec["nivel_riesgo"],
                "modelo_version": modelo_version,
                "fecha_prediccion": now.isoformat(),
                "contribuyente": rec.get("nombre_contribuyente") or rec.get("contribuyente"),
                "nombre_contribuyente": rec.get("nombre_contribuyente") or rec.get("contribuyente"),
                "dni_ruc": rec.get("dni_ruc"),
                "zona": rec.get("zona") or "Sin zona",
                "deuda_total": float(rec.get("deuda_total") or 0),
            }
            _memory_predictions.append(item)
            saved.append(item)
    return saved


def fetch_predicciones(page: int = 1, page_size: int = 50, nivel_riesgo: str | None = None) -> dict[str, Any]:
    offset = (page - 1) * page_size
    if use_database():
        db = _SessionLocal()
        try:
            base = (
                db.query(PrediccionMorosidad, Contribuyente, DeudaTributaria.deuda_total)
                .join(Contribuyente, PrediccionMorosidad.contribuyente_id == Contribuyente.id)
                .outerjoin(DeudaTributaria, DeudaTributaria.contribuyente_id == Contribuyente.id)
            )
            if nivel_riesgo:
                base = base.filter(PrediccionMorosidad.nivel_riesgo == nivel_riesgo.upper())
            total = base.count()
            rows = (
                base.order_by(PrediccionMorosidad.probabilidad.desc(), PrediccionMorosidad.id.desc())
                .offset(offset)
                .limit(page_size)
                .all()
            )
            items = [
                {
                    "id": pred.id,
                    "contribuyente_id": pred.contribuyente_id,
                    "contribuyente": c.nombre_contribuyente,
                    "dni_ruc": c.dni_ruc,
                    "zona": c.zona or "Sin zona",
                    "probabilidad": float(pred.probabilidad),
                    "nivel_riesgo": pred.nivel_riesgo,
                    "deuda_total": float(deuda_total) if deuda_total is not None else 0,
                    "modelo_version": pred.modelo_version,
                    "fecha_prediccion": pred.fecha_prediccion.isoformat(),
                }
                for pred, c, deuda_total in rows
            ]
        finally:
            db.close()
    else:
        pool = _memory_predictions
        if nivel_riesgo:
            pool = [p for p in pool if p.get("nivel_riesgo") == nivel_riesgo.upper()]
        total = len(pool)
        items = list(reversed(pool))[offset : offset + page_size]
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": max(1, (total + page_size - 1) // page_size),
        "source": "postgresql" if use_database() else "memory",
    }


def count_predicciones() -> int:
    if use_database():
        db = _SessionLocal()
        try:
            return int(db.query(func.count(PrediccionMorosidad.id)).scalar() or 0)
        finally:
            db.close()
    return len(_memory_predictions)


def has_ml_source_data() -> bool:
    if use_database():
        db = _SessionLocal()
        try:
            return (db.query(func.count(DeudaTributaria.id)).scalar() or 0) > 0
        finally:
            db.close()
    try:
        _, df_d = load_xlsx()
        return len(df_d) > 0
    except FileNotFoundError:
        return False


def fetch_predicciones_resumen() -> dict[str, Any]:
    empty = {
        "total": 0,
        "distribucion": {"ALTO": 0, "MEDIO": 0, "BAJO": 0},
        "por_zona": [],
        "top_alto": [],
        "modelo": None,
        "fecha_ultima": None,
    }
    if not use_database():
        total = len(_memory_predictions)
        if total == 0:
            return empty
        dist = {"ALTO": 0, "MEDIO": 0, "BAJO": 0}
        for p in _memory_predictions:
            dist[p.get("nivel_riesgo", "BAJO")] = dist.get(p.get("nivel_riesgo", "BAJO"), 0) + 1
        return {**empty, "total": total, "distribucion": dist}

    db = _SessionLocal()
    try:
        total = int(db.query(func.count(PrediccionMorosidad.id)).scalar() or 0)
        if total == 0:
            return empty

        dist_rows = (
            db.query(PrediccionMorosidad.nivel_riesgo, func.count(PrediccionMorosidad.id))
            .group_by(PrediccionMorosidad.nivel_riesgo)
            .all()
        )
        distribucion = {"ALTO": 0, "MEDIO": 0, "BAJO": 0}
        for nivel, cnt in dist_rows:
            distribucion[str(nivel)] = int(cnt)

        zona_rows = (
            db.query(
                func.coalesce(Contribuyente.zona, "Sin zona").label("zona"),
                PrediccionMorosidad.nivel_riesgo,
                func.count(PrediccionMorosidad.id),
            )
            .join(Contribuyente, PrediccionMorosidad.contribuyente_id == Contribuyente.id)
            .group_by(func.coalesce(Contribuyente.zona, "Sin zona"), PrediccionMorosidad.nivel_riesgo)
            .order_by(func.count(PrediccionMorosidad.id).desc())
            .limit(60)
            .all()
        )
        por_zona = [
            {"zona": str(zona), "nivel_riesgo": str(nivel), "cantidad": int(cnt)}
            for zona, nivel, cnt in zona_rows
        ]

        top_rows = (
            db.query(PrediccionMorosidad, Contribuyente, DeudaTributaria.deuda_total)
            .join(Contribuyente, PrediccionMorosidad.contribuyente_id == Contribuyente.id)
            .outerjoin(DeudaTributaria, DeudaTributaria.contribuyente_id == Contribuyente.id)
            .filter(PrediccionMorosidad.nivel_riesgo == "ALTO")
            .order_by(PrediccionMorosidad.probabilidad.desc())
            .limit(8)
            .all()
        )
        top_alto = [
            {
                "id": pred.id,
                "contribuyente": c.nombre_contribuyente,
                "dni_ruc": c.dni_ruc,
                "zona": c.zona or "Sin zona",
                "probabilidad": float(pred.probabilidad),
                "deuda_total": float(deuda_total) if deuda_total is not None else 0,
            }
            for pred, c, deuda_total in top_rows
        ]

        latest = (
            db.query(PrediccionMorosidad.modelo_version, PrediccionMorosidad.fecha_prediccion)
            .order_by(PrediccionMorosidad.fecha_prediccion.desc())
            .first()
        )
        return {
            "total": total,
            "distribucion": distribucion,
            "por_zona": por_zona,
            "top_alto": top_alto,
            "modelo": latest[0] if latest else None,
            "fecha_ultima": latest[1].isoformat() if latest and latest[1] else None,
        }
    finally:
        db.close()


def log_carga(
    *,
    nombre_archivo: str,
    usuario: str,
    filas_contrib: int,
    filas_deuda: int,
    filas_ok: int = 0,
    filas_error: int = 0,
    warnings: int = 0,
    estado: str = "COMPLETADO",
    mensaje: str | None = None,
) -> dict[str, Any]:
    global _memory_historial_cargas
    now = datetime.utcnow()
    item = {
        "nombre_archivo": nombre_archivo,
        "fecha_carga": now.isoformat(),
        "usuario": usuario,
        "filas_contrib": filas_contrib,
        "filas_deuda": filas_deuda,
        "filas_ok": filas_ok or (filas_contrib + filas_deuda),
        "filas_error": filas_error,
        "warnings": warnings,
        "estado": estado,
        "mensaje": mensaje,
    }

    if use_database():
        db = _SessionLocal()
        try:
            row = HistorialCarga(
                nombre_archivo=nombre_archivo,
                fecha_carga=now,
                usuario=usuario,
                filas_contrib=filas_contrib,
                filas_deuda=filas_deuda,
                filas_ok=filas_ok or (filas_contrib + filas_deuda),
                filas_error=filas_error,
                warnings=warnings,
                estado=estado,
                mensaje=mensaje,
            )
            db.add(row)
            db.commit()
            db.refresh(row)
            item["id"] = row.id
            return item
        finally:
            db.close()

    item["id"] = len(_memory_historial_cargas) + 1
    _memory_historial_cargas.insert(0, item)
    return item


def fetch_historial_cargas(page: int = 1, page_size: int = 20) -> dict[str, Any]:
    offset = (page - 1) * page_size
    if use_database():
        db = _SessionLocal()
        try:
            total = db.query(func.count(HistorialCarga.id)).scalar() or 0
            rows = (
                db.query(HistorialCarga)
                .order_by(HistorialCarga.fecha_carga.desc())
                .offset(offset)
                .limit(page_size)
                .all()
            )
            items = [
                {
                    "id": r.id,
                    "nombre_archivo": r.nombre_archivo,
                    "fecha_carga": r.fecha_carga.isoformat(),
                    "usuario": r.usuario,
                    "filas_contrib": r.filas_contrib,
                    "filas_deuda": r.filas_deuda,
                    "filas_ok": r.filas_ok,
                    "filas_error": r.filas_error,
                    "warnings": r.warnings,
                    "estado": r.estado,
                    "mensaje": r.mensaje,
                }
                for r in rows
            ]
        finally:
            db.close()
    else:
        total = len(_memory_historial_cargas)
        items = _memory_historial_cargas[offset : offset + page_size]

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": max(1, (total + page_size - 1) // page_size),
    }


def fetch_predicciones_export(
    nivel_riesgo: str | None = None,
    zona: str | None = None,
) -> list[dict[str, Any]]:
    nivel = nivel_riesgo.upper() if nivel_riesgo else None
    zona_filter = zona.strip() if zona and zona.strip() else None

    if use_database():
        db = _SessionLocal()
        try:
            base = (
                db.query(PrediccionMorosidad, Contribuyente, DeudaTributaria.deuda_total)
                .join(Contribuyente, PrediccionMorosidad.contribuyente_id == Contribuyente.id)
                .outerjoin(DeudaTributaria, DeudaTributaria.contribuyente_id == Contribuyente.id)
            )
            if nivel:
                base = base.filter(PrediccionMorosidad.nivel_riesgo == nivel)
            if zona_filter:
                base = base.filter(Contribuyente.zona == zona_filter)
            rows = base.order_by(
                PrediccionMorosidad.probabilidad.desc(), PrediccionMorosidad.id.desc()
            ).all()
            return [
                {
                    "id": pred.id,
                    "contribuyente_id": pred.contribuyente_id,
                    "contribuyente": c.nombre_contribuyente,
                    "dni_ruc": c.dni_ruc,
                    "zona": c.zona or "Sin zona",
                    "probabilidad": float(pred.probabilidad),
                    "nivel_riesgo": pred.nivel_riesgo,
                    "deuda_total": float(deuda_total) if deuda_total is not None else 0,
                    "modelo_version": pred.modelo_version,
                    "fecha_prediccion": pred.fecha_prediccion.isoformat(),
                }
                for pred, c, deuda_total in rows
            ]
        finally:
            db.close()

    pool = list(_memory_predictions)
    if nivel:
        pool = [p for p in pool if p.get("nivel_riesgo") == nivel]
    return list(reversed(pool))

