# Sistema inteligente de predicción de morosidad tributaria con IA aplicada al marketing digital de cobranza

Proyecto académico full-stack: predicción de morosidad tributaria (machine learning), dashboard analítico y módulo de campañas digitales de cobranza (segmentar → personalizar mensaje → medir).

**Repositorio:** https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza

> Prototipo académico con datos de demostración sintéticos. Copia independiente; no modifica el repositorio municipal original.

---

## Título oficial

**Sistema inteligente de predicción de morosidad tributaria con IA aplicada al marketing digital de cobranza y dashboard analítico**

| Campo | Valor |
|-------|--------|
| Curso | Inteligencia Artificial Aplicada al Marketing Digital |
| Área | Gestión de Datos, Inteligencia Artificial y Analítica |
| Autores | Cama Sánchez, Kevin Anthony · Enrique Cuba, Sergio Armando · Mendoza Huari, Ricardo · Palomino Sánchez, Alejandro Víctor |

---

## Qué incluye el sistema

1. **Dashboard** — KPIs de morosidad y análisis por zona  
2. **Predicciones** — clasificación de riesgo ALTO / MEDIO / BAJO (Random Forest)  
3. **Campañas IA** — segmentación, mensajes personalizados y métricas de seguimiento  
4. **Carga de datos** — importación de Excel de contribuyentes  
5. **Administración** — usuarios y roles (modo demo sin PostgreSQL)

---

## Despliegue (recomendado para evaluación)

Publicar API en Render y frontend en Vercel. Guía completa:

📘 **[GUIA_DESPLIEGUE.md](GUIA_DESPLIEGUE.md)**

Acceso de demostración:

| Usuario | Contraseña | Rol |
|---------|------------|-----|
| `gerente.rentas` | `Rentas2026!` | Acceso completo |
| `fiscalizacion` | `Fiscal2026!` | Fiscalización |
| `recaudacion` | `Recaud2026!` | Recaudación + campañas |
| `coactivo` | `Coactivo2026!` | Coactivo |

---

## Ejecución local (desarrollo)

Requisitos: Python 3.11+, Node.js 18+, Git. PostgreSQL es opcional.

```powershell
git clone https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza.git
cd Sistema_Morosidad_IA_Marketing_Digital_Cobranza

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

- Interfaz: http://127.0.0.1:5173  
- API / health: http://127.0.0.1:8000/api/health  

Sin `DATABASE_URL`, el sistema opera en **modo demo** (Excel + usuarios de prueba).

Excel de carga de contribuyentes: `backend/data/datos_limpios_post_etl.xlsx`  
(Se sube desde la vista **Cargar datos**; los archivos recibidos se guardan en `backend/uploads/`.)

---

## Estructura del repositorio

```
backend/          API FastAPI, ETL, ML y campañas
frontend/         React + Vite + Tailwind + ECharts
docs/             Manuales de usuario y técnico
docs/feria/       Informe, PPT y guion de presentación oral
GUIA_DESPLIEGUE.md
render.yaml
```

---

## Stack

Python · FastAPI · React 18 · Vite · Tailwind · ECharts · scikit-learn · PostgreSQL (opcional) · Groq (opcional, `GROQ_API_KEY`)

---

## Documentación de entrega

| Documento | Ruta |
|-----------|------|
| Informe de feria | `docs/feria/Informe_Feria_UNDC_Listo_Subir.docx` |
| Presentación PPT | `docs/feria/FORMATO_PPT_VII_Jornada_COMPLETO.pptx` |
| Guion de exposición oral | `docs/feria/Guion_Presentacion_Oral.md` |
| Manual de usuario | `docs/01_Manual_Usuario_MDNI.pdf` |
| Manual técnico | `docs/02_Manual_Tecnico_MDNI.pdf` |
| Cumplimiento de objetivos | `docs/CUMPLIMIENTO_OBJETIVOS.md` |
