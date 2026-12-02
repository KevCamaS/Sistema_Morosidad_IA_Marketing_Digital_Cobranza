# Despliegue (resumen técnico)

Para la guía detallada orientada al equipo (pantallas y checklist), usa:

👉 **[GUIA_DESPLIEGUE.md](GUIA_DESPLIEGUE.md)**

## Plataformas

| Componente | Plataforma | Root |
|------------|------------|------|
| API | Render (`render.yaml`) | `backend` |
| UI | Vercel | `frontend` |

Repo: https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza

## Variables mínimas

**Render**

- `DEMO_MODE=1`
- `ALLOWED_ORIGINS=*`
- `MODEL_PATH=models/modelo_seleccionado.pkl`

**Vercel**

- `VITE_API_URL=https://TU-API.onrender.com` (sin `/` final)

## Login demo

`gerente.rentas` / `Rentas2026!`
