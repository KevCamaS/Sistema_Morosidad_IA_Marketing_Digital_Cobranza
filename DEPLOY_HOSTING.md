# Despliegue en producción — MDNI Sistema de Morosidad

## Resumen

| Componente | Plataforma | URL (ejemplo) |
|------------|------------|---------------|
| Backend API + PostgreSQL | [Render](https://render.com) | `https://mdni-api.onrender.com` |
| Frontend web | [Vercel](https://vercel.com) | `https://mdni-morosidad.vercel.app` |
| Código fuente | GitHub | `KevCamaS/mdni---sistema---morosidad` |

---

## Parte 1 — Render (Backend + Base de datos)

### 1. Crear servicios desde Blueprint

1. Entra a [dashboard.render.com](https://dashboard.render.com)
2. **New +** → **Blueprint**
3. Conecta el repo `mdni---sistema---morosidad`
4. Render detectará `render.yaml` y creará:
   - **mdni-api** (Web Service Python)
   - **mdni-db** (PostgreSQL gratuito)

### 2. Inicializar la base de datos

En Render → **mdni-db** → **Connect** → abre **External Connection** o **PSQL**.

Ejecuta en este orden (desde pgAdmin o psql conectado a Render):

```
1. Actividad_9/04_Script_DDL_PostgreSQL.sql   (schema completo)
2. backend/sql/002_roles_usuarios.sql
3. backend/sql/003_historial_accesos.sql
4. Actividad_12/05_Script_Carga_Datos_PostgreSQL.sql   (datos)
```

### 3. Crear usuarios beneficiarios

En Render → **mdni-api** → **Shell**:

```bash
python scripts/seed_users.py
```

Usuarios creados:

| Usuario | Contraseña | Perfil |
|---------|------------|--------|
| gerente.rentas | Rentas2026! | Gerente del Área de Rentas |
| fiscalizacion | Fiscal2026! | Subgerente de Fiscalización |
| recaudacion | Recaud2026! | Subgerente de Recaudación |
| coactivo | Coactivo2026! | Subgerente de Coactivo |

### 4. Verificar backend

Abre: `https://TU-API.onrender.com/api/health`

Debe responder:
```json
{"status":"ok","database":"connected","model_exists":true}
```

Copia la URL del API (sin barra final).

---

## Parte 2 — Vercel (Frontend)

### 1. Importar proyecto

1. Entra a [vercel.com/new](https://vercel.com/new)
2. Importa el repo `mdni---sistema---morosidad`
3. Configuración:
   - **Root Directory:** `frontend`
   - **Framework Preset:** Vite
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`

### 2. Variable de entorno

| Variable | Valor |
|----------|-------|
| `VITE_API_URL` | `https://TU-API.onrender.com` |

### 3. Deploy

Clic en **Deploy**. Al terminar, copia la URL de Vercel (ej. `https://mdni-morosidad.vercel.app`).

---

## Parte 3 — Conectar Frontend ↔ Backend

En Render → **mdni-api** → **Environment**:

| Variable | Valor |
|----------|-------|
| `ALLOWED_ORIGINS` | `https://TU-FRONTEND.vercel.app` |

Guarda → Render redeployará automáticamente.

---

## Parte 4 — Prueba final

1. Abre la URL de Vercel
2. Login con `gerente.rentas` / `Rentas2026!`
3. Verifica Dashboard, Predicciones y Administración
4. Prueba modo oscuro/claro en la barra lateral

---

## Notas importantes

- **Plan gratuito Render:** el servicio se duerme tras ~15 min sin uso; el primer acceso puede tardar ~30 s.
- **Cambiar contraseñas:** el gerente puede crear usuarios desde **Administración**; cambie las contraseñas iniciales antes de entregar al beneficiario.
- **SECRET_KEY:** Render la genera automáticamente; no la comparta.
- **Modelo ML:** incluido en el repo (`backend/models/modelo_seleccionado.pkl`).

---

## Desarrollo local (referencia)

```powershell
# Terminal 1 — Backend
cd sistema\backend
python scripts\seed_users.py
python main.py

# Terminal 2 — Frontend
cd sistema\frontend
npm install
npm run dev
```

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Login: `gerente.rentas` / `Rentas2026!`
