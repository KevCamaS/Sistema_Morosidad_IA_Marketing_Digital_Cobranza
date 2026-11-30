# -*- coding: utf-8 -*-
"""Seed usuarios MDNI — 4 beneficiarios del Área de Rentas MDNI."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.auth import hash_password
from app.database import Usuario, ensure_audit_table, use_database
import app.database as dbmod
from sqlalchemy import text

# Personal beneficiario municipal (Área de Rentas — MDNI)
DEFAULT_USERS = [
    ("gerente.rentas", "Rentas2026!", "Gerente del Área de Rentas", "GERENTE_RENTAS"),
    ("fiscalizacion", "Fiscal2026!", "Subgerente de Fiscalización", "FISCALIZACION"),
    ("recaudacion", "Recaud2026!", "Subgerente de Recaudación", "RECAUDACION"),
    ("coactivo", "Coactivo2026!", "Subgerente de Coactivo", "COACTIVO"),
]

# Cuentas heredadas de desarrollo o pruebas — se eliminan al ejecutar el seed
LEGACY_USERNAMES = (
    "admin",
    "analista",
    "consulta",
    "kevin.cama",
    "angel.garay",
    "ricardo.mendoza",
    "oscar.yaranga",
)


def main():
    from app.config import DATABASE_URL

    if not use_database():
        db_hint = DATABASE_URL.split("@")[-1] if "@" in DATABASE_URL else DATABASE_URL
        print("ERROR: No se pudo conectar a PostgreSQL.")
        print(f"  Destino: {db_hint}")
        print()
        print("Solucion en PowerShell (cambia TU_CONTRASEÑA):")
        print('  $env:DATABASE_URL = "postgresql://postgres:TU_CONTRASEÑA@localhost:5432/mdni"')
        print("  python scripts/seed_users.py")
        return 1

    ensure_audit_table()
    active = {u[0] for u in DEFAULT_USERS}
    db = dbmod._SessionLocal()
    try:
        for username, password, nombre, rol in DEFAULT_USERS:
            exists = db.query(Usuario).filter(Usuario.username == username).first()
            if exists:
                exists.password_hash = hash_password(password)
                exists.rol = rol
                exists.nombre_completo = nombre
                exists.activo = True
            else:
                db.add(
                    Usuario(
                        username=username,
                        password_hash=hash_password(password),
                        nombre_completo=nombre,
                        rol=rol,
                        activo=True,
                    )
                )

        for legacy in LEGACY_USERNAMES:
            if legacy not in active:
                db.query(Usuario).filter(Usuario.username == legacy).delete()

        db.commit()

        with dbmod._engine.begin() as conn:
            conn.execute(text("ALTER TABLE mdni.usuarios DROP CONSTRAINT IF EXISTS usuarios_rol_check"))
            conn.execute(
                text(
                    "ALTER TABLE mdni.usuarios ADD CONSTRAINT usuarios_rol_check CHECK ("
                    "rol IN ('GERENTE_RENTAS', 'FISCALIZACION', 'RECAUDACION', 'COACTIVO'))"
                )
            )

        print(f"OK: {len(DEFAULT_USERS)} usuarios beneficiarios MDNI listos.")
        print("  Gerente del Área de Rentas      -> gerente.rentas")
        print("  Subgerente de Fiscalización     -> fiscalizacion")
        print("  Subgerente de Recaudación       -> recaudacion")
        print("  Subgerente de Coactivo          -> coactivo")
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
