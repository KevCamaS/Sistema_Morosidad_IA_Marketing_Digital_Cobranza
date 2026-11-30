@echo off
chcp 65001 >nul
title MDNI - Crear usuarios del sistema
echo.
echo ============================================
echo   CREAR USUARIOS MDNI (Area de Rentas)
echo ============================================
echo.

cd /d "%~dp0"

set /p PGPASS=Contraseña del usuario postgres en PostgreSQL: 
set "DATABASE_URL=postgresql://postgres:%PGPASS%@localhost:5432/mdni"

python scripts/seed_users.py
set PGPASS=
echo.
pause
