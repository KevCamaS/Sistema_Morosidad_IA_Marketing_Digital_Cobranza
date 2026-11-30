-- Historial de accesos al sistema (auditoría de seguridad)
CREATE TABLE IF NOT EXISTS mdni.historial_accesos (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER REFERENCES mdni.usuarios(id) ON DELETE SET NULL,
    username VARCHAR(50) NOT NULL,
    nombre_completo VARCHAR(150),
    rol VARCHAR(30),
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    exito BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_acceso TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_historial_accesos_fecha ON mdni.historial_accesos(fecha_acceso DESC);
CREATE INDEX IF NOT EXISTS idx_historial_accesos_usuario ON mdni.historial_accesos(username);

ALTER TABLE mdni.historial_accesos ADD COLUMN IF NOT EXISTS evento VARCHAR(20) NOT NULL DEFAULT 'ENTRADA';

-- Roles vigentes: solo los 4 beneficiarios del área de Rentas
ALTER TABLE mdni.usuarios DROP CONSTRAINT IF EXISTS usuarios_rol_check;
ALTER TABLE mdni.usuarios ADD CONSTRAINT usuarios_rol_check CHECK (
    rol IN ('GERENTE_RENTAS', 'FISCALIZACION', 'RECAUDACION', 'COACTIVO')
);
