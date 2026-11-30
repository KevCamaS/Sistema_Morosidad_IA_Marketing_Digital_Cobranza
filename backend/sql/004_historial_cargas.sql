-- RF-06: Historial de cargas Excel (Actividad 9 + sistema web)
CREATE TABLE IF NOT EXISTS mdni.historial_cargas (
    id              SERIAL PRIMARY KEY,
    nombre_archivo  VARCHAR(255) NOT NULL,
    fecha_carga     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario         VARCHAR(100) NOT NULL,
    filas_contrib   INTEGER NOT NULL DEFAULT 0,
    filas_deuda     INTEGER NOT NULL DEFAULT 0,
    filas_ok        INTEGER NOT NULL DEFAULT 0,
    filas_error     INTEGER NOT NULL DEFAULT 0,
    warnings        INTEGER NOT NULL DEFAULT 0,
    estado          VARCHAR(30) NOT NULL DEFAULT 'COMPLETADO',
    mensaje         TEXT
);

CREATE INDEX IF NOT EXISTS idx_historial_cargas_fecha ON mdni.historial_cargas(fecha_carga DESC);
