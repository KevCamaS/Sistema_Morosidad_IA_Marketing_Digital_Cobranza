-- Actividad 9: Modelo relacional PostgreSQL - MDNI
-- Sistema de prediccion de morosidad tributaria
-- Version 1.0 | 18 de junio de 2026

CREATE SCHEMA IF NOT EXISTS mdni;
SET search_path TO mdni, public;

-- Tabla principal de contribuyentes
CREATE TABLE IF NOT EXISTS contribuyentes (
    id                  INTEGER PRIMARY KEY,
    dni_ruc             VARCHAR(15),
    nombre_contribuyente VARCHAR(255) NOT NULL,
    tipo_contribuyente  VARCHAR(20) NOT NULL
        CHECK (tipo_contribuyente IN ('NATURAL', 'JURIDICA', 'NO DEFINIDO')),
    zona                VARCHAR(100),
    direccion           VARCHAR(255),
    tipo_predio         VARCHAR(20) NOT NULL
        CHECK (tipo_predio IN ('URBANO', 'RUSTICO', 'NO DEFINIDO')),
    valor_autoavaluo    DECIMAL(12,2) NOT NULL CHECK (valor_autoavaluo >= 0),
    n_predios           INTEGER NOT NULL DEFAULT 1 CHECK (n_predios >= 1),
    telefono            VARCHAR(20),
    origen_datos        VARCHAR(10) NOT NULL DEFAULT 'OFICIAL'
        CHECK (origen_datos IN ('OFICIAL', 'SINTETICO')),
    tiene_deuda         BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Obligaciones y morosidad tributaria
CREATE TABLE IF NOT EXISTS deuda_tributaria (
    id                  SERIAL PRIMARY KEY,
    contribuyente_id    INTEGER NOT NULL REFERENCES contribuyentes(id) ON DELETE CASCADE,
    anio_tributario     INTEGER NOT NULL DEFAULT 2025,
    impuesto_predial    DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (impuesto_predial >= 0),
    arbitrios           DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (arbitrios >= 0),
    total_obligacion    DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (total_obligacion >= 0),
    estado_pago         VARCHAR(20) NOT NULL
        CHECK (estado_pago IN ('PENDIENTE', 'PAGO PARCIAL', 'CANCELADO', 'SIN OBLIGACION')),
    monto_pagado        DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (monto_pagado >= 0),
    deuda_pendiente     DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (deuda_pendiente >= 0),
    interes_mora        DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (interes_mora >= 0),
    deuda_total         DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (deuda_total >= 0),
    fecha_pago          DATE,
    n_notificaciones    INTEGER NOT NULL DEFAULT 0 CHECK (n_notificaciones >= 0),
    es_moroso           VARCHAR(2) NOT NULL CHECK (es_moroso IN ('SI', 'NO')),
    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (contribuyente_id, anio_tributario)
);

-- Historial de cargas ETL
CREATE TABLE IF NOT EXISTS historial_cargas (
    id              SERIAL PRIMARY KEY,
    nombre_archivo  VARCHAR(255) NOT NULL,
    fecha_carga     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario         VARCHAR(100) NOT NULL,
    filas_contrib   INTEGER NOT NULL DEFAULT 0,
    filas_deuda     INTEGER NOT NULL DEFAULT 0,
    filas_ok        INTEGER NOT NULL DEFAULT 0,
    filas_error     INTEGER NOT NULL DEFAULT 0,
    warnings        INTEGER NOT NULL DEFAULT 0,
    estado          VARCHAR(20) NOT NULL DEFAULT 'COMPLETADO'
        CHECK (estado IN ('COMPLETADO', 'PARCIAL', 'FALLIDO')),
    mensaje         TEXT
);

-- Staging ETL (Actividad 8)
CREATE TABLE IF NOT EXISTS staging_contribuyentes (
    LIKE contribuyentes INCLUDING ALL
);

CREATE TABLE IF NOT EXISTS staging_deuda_tributaria (
    LIKE deuda_tributaria INCLUDING ALL
);

-- Usuarios del sistema (RF-23 a RF-26)
CREATE TABLE IF NOT EXISTS usuarios (
    id              SERIAL PRIMARY KEY,
    username        VARCHAR(50) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    nombre_completo VARCHAR(150) NOT NULL,
    rol             VARCHAR(20) NOT NULL DEFAULT 'CONSULTA'
        CHECK (rol IN ('ADMINISTRADOR', 'CONSULTA')),
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Predicciones ML (Actividad 23 - tabla preparada)
CREATE TABLE IF NOT EXISTS predicciones_morosidad (
    id                  SERIAL PRIMARY KEY,
    contribuyente_id    INTEGER NOT NULL REFERENCES contribuyentes(id) ON DELETE CASCADE,
    probabilidad        DECIMAL(5,4) NOT NULL CHECK (probabilidad BETWEEN 0 AND 1),
    nivel_riesgo        VARCHAR(10) NOT NULL CHECK (nivel_riesgo IN ('ALTO', 'MEDIO', 'BAJO')),
    modelo_version      VARCHAR(50) NOT NULL,
    fecha_prediccion    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Indices de rendimiento
CREATE INDEX IF NOT EXISTS idx_contribuyentes_zona ON contribuyentes(zona);
CREATE INDEX IF NOT EXISTS idx_contribuyentes_tipo ON contribuyentes(tipo_contribuyente);
CREATE INDEX IF NOT EXISTS idx_contribuyentes_origen ON contribuyentes(origen_datos);
CREATE INDEX IF NOT EXISTS idx_deuda_contribuyente ON deuda_tributaria(contribuyente_id);
CREATE INDEX IF NOT EXISTS idx_deuda_es_moroso ON deuda_tributaria(es_moroso);
CREATE INDEX IF NOT EXISTS idx_deuda_estado ON deuda_tributaria(estado_pago);
CREATE INDEX IF NOT EXISTS idx_deuda_anio ON deuda_tributaria(anio_tributario);
CREATE INDEX IF NOT EXISTS idx_prediccion_contrib ON predicciones_morosidad(contribuyente_id);
CREATE INDEX IF NOT EXISTS idx_prediccion_riesgo ON predicciones_morosidad(nivel_riesgo);
