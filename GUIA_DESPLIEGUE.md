# Guía de despliegue (para compartir sin instalar nada en la PC)

El compañero **no necesita instalar Python ni Node** si el sistema está en internet.

| Parte | Dónde se publica | Qué hace |
|-------|------------------|----------|
| Backend (API + ML + campañas) | [Render](https://render.com) — plan free | Responde en `https://….onrender.com` |
| Frontend (pantallas) | [Vercel](https://vercel.com) — plan free | Web en `https://….vercel.app` |

**Repo a conectar:**  
https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza

**Login cuando ya esté desplegado:**  
`gerente.rentas` / `Rentas2026!`

---

## Antes de empezar (solo quien despliega — una vez)

1. Cuenta en GitHub con acceso al repo (ya está).
2. Crear cuenta gratis en **Render** con el mismo GitHub: https://dashboard.render.com  
3. Crear cuenta gratis en **Vercel** con el mismo GitHub: https://vercel.com/signup  

Tiempo estimado: **15–25 minutos** la primera vez.

---

## Parte 1 — Backend en Render

### 1.1 Crear el servicio

1. Entra a https://dashboard.render.com  
2. **New +** → **Blueprint**  
   (si no aparece Blueprint: **New +** → **Web Service** y elige el repo)  
3. Conecta GitHub y selecciona:  
   `KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza`  
4. Si usas Blueprint, Render lee `render.yaml` y propone  
   **morosidad-ia-marketing-api** → **Apply**.  
5. Si usas Web Service manual, configura:

| Campo | Valor |
|-------|--------|
| Name | `morosidad-ia-marketing-api` |
| Root Directory | `backend` |
| Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Instance | Free |

### 1.2 Variables de entorno (Environment)

En el servicio → **Environment** → asegúrate de tener:

| Key | Value |
|-----|--------|
| `DEMO_MODE` | `1` |
| `ALLOWED_ORIGINS` | `*` |
| `MODEL_PATH` | `models/modelo_seleccionado.pkl` |
| `JWT_EXPIRE_MINUTES` | `480` |
| `SECRET_KEY` | (Generate / déjala la que Render cree) |

**No hace falta** `DATABASE_URL` para la demo académica (usa Excel + usuarios demo).

### 1.3 Esperar el deploy

1. Pestaña **Logs** / **Events** hasta que diga *Live* / *Deploy succeeded*.  
2. Copia la URL pública, por ejemplo:  
   `https://morosidad-ia-marketing-api.onrender.com`  
3. Prueba en el navegador:  
   `https://TU-API.onrender.com/api/health`  

Debe verse algo como:

```json
{"status":"ok","demo_mode":true,"database":"fallback_xlsx", ...}
```

Si tarda ~1 minuto la primera vez: normal en plan free (el servicio “se duerme”).

---

## Parte 2 — Frontend en Vercel

### 2.1 Importar el proyecto

1. Entra a https://vercel.com/new  
2. **Import** el repo `Sistema_Morosidad_IA_Marketing_Digital_Cobranza`  
3. Configuración importante:

| Campo | Valor |
|-------|--------|
| **Root Directory** | `frontend` ← clic en *Edit* y elige esa carpeta |
| Framework Preset | Vite |
| Build Command | `npm run build` |
| Output Directory | `dist` |
| Install Command | `npm install` |

### 2.2 Variable de entorno (obligatoria)

En **Environment Variables** agrega:

| Name | Value |
|------|--------|
| `VITE_API_URL` | `https://TU-API.onrender.com` |

⚠️ **Sin barra al final.**  
Ejemplo correcto: `https://morosidad-ia-marketing-api.onrender.com`  
Incorrecto: `https://….onrender.com/`

Ámbito: Production (y Preview si quieres).

### 2.3 Deploy

1. **Deploy**  
2. Cuando termine, copia la URL: `https://algo.vercel.app`  
3. Abre esa URL → login con `gerente.rentas` / `Rentas2026!`

---

## Parte 3 — Qué compartirle a tu compañero

Solo envíale **el link de Vercel** (la web):

```
https://TU-APP.vercel.app
Usuario: gerente.rentas
Clave: Rentas2026!
```

Él **no instala nada**: abre el navegador y entra.

Opcional: también el health del API  
`https://TU-API.onrender.com/api/health`

---

## Parte 4 — Checklist si algo falla

| Problema | Qué hacer |
|----------|-----------|
| Vercel abre pero login falla / “no conecta” | Revisa `VITE_API_URL` (sin `/` final) y **Redeploy** el frontend |
| Primer acceso muy lento | Render free dormido: espera 30–60 s y recarga |
| `/api/health` no carga | Mira Logs en Render; confirma Root Directory = `backend` |
| CORS / bloqueo en consola del navegador | En Render, `ALLOWED_ORIGINS=*` y redespliega |
| 404 en rutas de Vercel al refrescar | Ya está el rewrite en `frontend/vercel.json`; confirma Root = `frontend` |
| Predicciones vacías al inicio | Espera 1–2 min tras despertar el API (el modelo carga en background) |

---

## Parte 5 — Actualizar después de un cambio en GitHub

1. `git push` a `main` (como ya hacen)  
2. Render y Vercel suelen redesplegar solos si están conectados al repo  
3. Si no: en Render **Manual Deploy** → *Deploy latest commit*  
4. En Vercel → *Redeploy*

---

## Resumen rápido (orden)

1. Render → API en vivo → copiar URL  
2. Vercel → Root `frontend` → `VITE_API_URL` = URL del API → Deploy  
3. Probar login en la URL de Vercel  
4. Compartir solo el link de Vercel + credenciales  

Documentación técnica adicional: `DEPLOY_HOSTING.md`  
Repo: https://github.com/KevCamaS/Sistema_Morosidad_IA_Marketing_Digital_Cobranza
