# Morosidad + IA Marketing Digital de Cobranza

Sistema académico full-stack: predicción de morosidad tributaria (ML), dashboard analítico y **módulo de campañas IA** (segmentar → mensaje → medir).

**Repositorio:** https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza

> Copia independiente de un proyecto RSU. Datos de demostración **sintéticos**. No modifica el repositorio municipal original.

---

## Requisitos (cualquier PC del equipo)

- Windows 10/11
- **Python 3.11+** (`python --version`)
- **Node.js 18+** (`node --version`)
- **Git**

PostgreSQL es **opcional**. Sin Postgres el sistema arranca en **modo demo** (Excel + login demo + campañas).

---

## Cómo compartirlo con un compañero (recomendado)

**Sin instalar nada en su PC:** despliega una vez en Render + Vercel y mándale el link web.

📘 Guía paso a paso: **[GUIA_DESPLIEGUE.md](GUIA_DESPLIEGUE.md)**

Cuando esté publicado:
- Web: `https://tu-app.vercel.app`
- Login: `gerente.rentas` / `Rentas2026!`

---

## Instalación local (solo si quieres desarrollar en tu PC)

```powershell
git clone https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza.git
cd Sistema_Morosidad_IA_Marketing_Digital_Cobranza
INSTALAR_LOCAL.bat
INICIAR_DEMO_FERIA.bat
```

Abrir: **http://127.0.0.1:5173**

### Credenciales demo

| Usuario | Contraseña | Rol |
|---------|------------|-----|
| `gerente.rentas` | `Rentas2026!` | Acceso completo (incluye Campañas IA) |
| `fiscalizacion` | `Fiscal2026!` | Fiscalización |
| `recaudacion` | `Recaud2026!` | Recaudación + campañas |
| `coactivo` | `Coactivo2026!` | Coactivo |

### Qué mostrar

1. **Dashboard** — KPIs y morosidad por zona  
2. **Predicciones** — riesgo ALTO / MEDIO / BAJO (Random Forest)  
3. **Campañas IA** — segmentar, generar mensajes, ver métricas  

---

## Instalación manual (si los .bat fallan)

```powershell
# Backend
cd backend
python -m pip install -r requirements.txt
copy .env.example .env
python -m uvicorn main:app --host 127.0.0.1 --port 8000

# Frontend (otra terminal)
cd frontend
npm install
npm run dev
```

Health check: http://127.0.0.1:8000/api/health  
Debe responder `"demo_mode": true` si no hay PostgreSQL.

---

## PostgreSQL (opcional, más adelante)

1. Crear BD `mdni`  
2. Ejecutar `backend/sql/001_ddl_mdni.sql` y luego `002`, `003`, `004`  
3. Configurar `DATABASE_URL` en `backend/.env`  
4. `python backend/scripts/seed_users.py`  
5. Poner `DEMO_MODE=0` si quieres forzar solo BD  

---

## Estructura

```
backend/     API FastAPI + ETL + ML + campañas
frontend/    React + Vite + Tailwind + ECharts
docs/        Manuales + docs/feria (informe y PPT)
INICIAR_DEMO_FERIA.bat   Arranque recomendado para el equipo
INSTALAR_LOCAL.bat       Instala Python/Node deps
DEPLOY_HOSTING.md        Render + Vercel
```

---

## Stack

Python · FastAPI · React 18 · Vite · Tailwind · ECharts · scikit-learn · PostgreSQL (opcional) · Groq opcional (`GROQ_API_KEY`)

---

## Documentación de feria

- Informe: `docs/feria/Informe_Feria_UNDC_Listo_Subir.docx`  
- PPT / formatos: `docs/feria/`  
- Guía rápida demo: `docs/feria/CREDENCIALES_Y_DEMO.md`  

---

## Actualizar el código en la PC del compañero

```powershell
cd Sistema_Morosidad_IA_Marketing_Digital_Cobranza
git pull
```
