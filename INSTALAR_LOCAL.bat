@echo off
chcp 65001 >nul
title Instalacion - Morosidad IA Marketing Cobranza
echo.
echo ============================================
echo   INSTALACION LOCAL (equipo / otra PC)
echo ============================================
echo.

cd /d "%~dp0"

echo [1/3] Dependencias backend (Python)...
cd backend
python -m pip install -r requirements.txt
if errorlevel 1 goto error

echo.
echo [2/3] Dependencias frontend (Node)...
cd ..\frontend
call npm install
if errorlevel 1 goto error

echo.
echo [3/3] Archivo .env...
cd ..\backend
if not exist ".env" (
    copy .env.example .env >nul
    echo Se creo backend\.env ^(DEMO_MODE=auto; Postgres opcional^).
) else (
    echo backend\.env ya existe.
)

echo.
echo ============================================
echo   Listo
echo ============================================
echo.
echo Siguiente paso:
echo   Ejecutar INICIAR_DEMO_FERIA.bat
echo   Abrir http://127.0.0.1:5173
echo   Login: gerente.rentas / Rentas2026!
echo.
echo PostgreSQL NO es obligatorio para la demo.
echo.
pause
exit /b 0

:error
echo.
echo ERROR en la instalacion. Revise Python/Node e internet.
pause
exit /b 1
