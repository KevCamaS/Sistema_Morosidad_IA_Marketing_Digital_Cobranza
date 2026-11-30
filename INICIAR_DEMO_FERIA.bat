@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo === Morosidad + IA Marketing Digital de Cobranza (demo feria) ===
echo Backend: http://127.0.0.1:8000
echo Frontend: http://127.0.0.1:5173
echo Login: gerente.rentas / Rentas2026!
echo.

start "MDNI-API" cmd /k "cd /d ""%~dp0backend"" && python -m uvicorn main:app --host 127.0.0.1 --port 8000"
timeout /t 4 /nobreak >nul
start "MDNI-UI" cmd /k "cd /d ""%~dp0frontend"" && npm run dev"
timeout /t 5 /nobreak >nul
start "" "http://127.0.0.1:5173"

echo Listo. Cierre las ventanas MDNI-API y MDNI-UI para detener.
pause
