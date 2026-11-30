@echo off
chcp 65001 >nul
title MDNI - Instalacion local
echo.
echo ============================================
echo   INSTALACION LOCAL - Sistema MDNI
echo ============================================
echo.

cd /d "%~dp0"

echo [1/3] Instalando dependencias backend...
cd backend
pip install -r requirements.txt
if errorlevel 1 goto error

echo.
echo [2/3] Instalando dependencias frontend...
cd ..\frontend
call npm install
if errorlevel 1 goto error

echo.
echo [3/3] Verificando configuracion...
cd ..\backend
if not exist ".env" (
    copy .env.example .env >nul
    echo Se creo backend\.env — edite su contraseña PostgreSQL antes de continuar.
) else (
    echo backend\.env ya existe.
)

echo.
echo ============================================
echo   Instalacion completada
echo ============================================
echo.
echo Pasos siguientes:
echo   1. PostgreSQL corriendo con base de datos "mdni"
echo   2. Ejecutar scripts SQL en backend\sql\ (ver README.md)
echo   3. Ejecutar backend\SEED_USUARIOS.bat
echo   4. Ejecutar INICIAR_SISTEMA.bat
echo.
pause
exit /b 0

:error
echo.
echo ERROR en la instalacion. Revise los mensajes anteriores.
pause
exit /b 1
