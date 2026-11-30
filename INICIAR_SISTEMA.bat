@echo off
chcp 65001 >nul
title Sistema MDNI - Iniciar
echo.
echo ============================================
echo   SISTEMA MDNI
echo   Backend : http://localhost:8000
echo   Frontend: http://127.0.0.1:5173
echo ============================================
echo.

if not exist "backend\.env" (
    echo [AVISO] No existe backend\.env
    echo Copie backend\.env.example a backend\.env y configure su contraseña PostgreSQL.
    echo.
)

echo Liberando puertos...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000 " ^| findstr "LISTENING"') do taskkill /PID %%a /F >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173 " ^| findstr "LISTENING"') do taskkill /PID %%a /F >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5174 " ^| findstr "LISTENING"') do taskkill /PID %%a /F >nul 2>&1
timeout /t 2 /nobreak >nul

start "MDNI Backend" cmd /k "cd /d "%~dp0backend" && python main.py"
timeout /t 4 /nobreak >nul
start "MDNI Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"
echo.
echo Abra http://127.0.0.1:5173 en el navegador.
pause
