-- Ampliacion roles usuarios MDNI (Act. 26)
ALTER TABLE mdni.usuarios DROP CONSTRAINT IF EXISTS usuarios_rol_check;
ALTER TABLE mdni.usuarios ALTER COLUMN rol TYPE VARCHAR(30);
ALTER TABLE mdni.usuarios ADD CONSTRAINT usuarios_rol_check CHECK (
    rol IN (
        'ADMINISTRADOR', 'GERENTE_RENTAS', 'FISCALIZACION',
        'RECAUDACION', 'COACTIVO', 'ANALISTA', 'CONSULTA'
    )
);
