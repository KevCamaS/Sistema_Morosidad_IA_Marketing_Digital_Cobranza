# Despliegue — Morosidad + IA Marketing Digital de Cobranza

Repo: https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza

| Componente | Plataforma |
|------------|------------|
| Backend API | [Render](https://render.com) (Blueprint `render.yaml`) |
| Frontend | [Vercel](https://vercel.com) (carpeta `frontend`) |

## Render (API)

1. [dashboard.render.com](https://dashboard.render.com) → **New +** → **Blueprint**
2. Conecta el repo `Sistema_Morosidad_IA_Marketing_Digital_Cobranza`
3. Aplica el Blueprint (`morosidad-ia-marketing-api`)
4. En **Environment** deja `DEMO_MODE=1` (demo feria con Excel + login demo, sin Postgres obligatorio)
5. Cuando tengas la URL de Vercel, pon en `ALLOWED_ORIGINS` esa URL (ej. `https://tu-app.vercel.app`)
6. Health: `https://TU-API.onrender.com/api/health`

Login demo: `gerente.rentas` / `Rentas2026!`

### Postgres opcional (producción)

Si más adelante usas PostgreSQL en Render:

1. Crea una DB y asigna `DATABASE_URL`
2. Ejecuta `backend/sql/001_ddl_mdni.sql` + `002` + `003` + `004`
3. `python scripts/seed_users.py`
4. Pon `DEMO_MODE=0`

## Vercel (Frontend)

1. [vercel.com/new](https://vercel.com/new) → importa el mismo repo
2. **Root Directory:** `frontend`
3. Framework: Vite · Build: `npm run build` · Output: `dist`
4. Variable:

| Variable | Valor |
|----------|-------|
| `VITE_API_URL` | `https://TU-API.onrender.com` (sin barra final) |

5. Deploy

## Prueba

1. Abrir URL de Vercel  
2. Login `gerente.rentas` / `Rentas2026!`  
3. Dashboard → Predicciones → **Campañas IA**

## Notas

- Plan free de Render duerme ~15 min; el primer hit puede tardar ~30–60 s.
- Documentación feria: `docs/feria/` (DOC + PPT).
- LLM opcional: `GROQ_API_KEY` en Render Environment.
