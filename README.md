# MDNI — Sistema de Morosidad Tributaria
# Municipalidad Distrital de Nuevo Imperial

## Requisitos

- **Python 3.11+**
- **Node.js 18+**
- **PostgreSQL 15+** con base de datos `mdni` creada
- **Git**

## Instalación rápida (compañero del equipo)

```powershell
git clone https://github.com/KevCamaS/mdni---sistema---morosidad.git
cd mdni---sistema---morosidad
INSTALAR_LOCAL.bat
```

Luego:

1. Editar `backend/.env` con la contraseña de PostgreSQL (copiar desde `.env.example`).
2. Ejecutar en pgAdmin los SQL en orden:
   - `backend/sql/002_roles_usuarios.sql`
   - `backend/sql/003_historial_accesos.sql`
   - *(Los datos y DDL principal se cargan desde los scripts del proyecto RSU — ver equipo.)*
3. Ejecutar `backend/SEED_USUARIOS.bat` para crear los 4 usuarios beneficiarios.
4. Ejecutar `INICIAR_SISTEMA.bat`.
5. Abrir **http://127.0.0.1:5173**

## Instalación manual

```powershell
# Backend
cd backend
pip install -r requirements.txt
copy .env.example .env
# Editar .env con DATABASE_URL
python scripts/seed_users.py
python main.py

# Frontend (otra terminal)
cd frontend
npm install
npm run dev
```

## Usuarios beneficiarios

| Usuario | Contraseña | Perfil |
|---------|------------|--------|
| gerente.rentas | Rentas2026! | Gerente del Área de Rentas |
| fiscalizacion | Fiscal2026! | Subgerente de Fiscalización |
| recaudacion | Recaud2026! | Subgerente de Recaudación |
| coactivo | Coactivo2026! | Subgerente de Coactivo |

## Estructura

```
backend/          API FastAPI + ML + ETL
frontend/         Dashboard React + Vite
INICIAR_SISTEMA.bat    Levanta backend + frontend
INSTALAR_LOCAL.bat     Instala dependencias
DEPLOY_HOSTING.md      Guía para producción (Render + Vercel)
```

## Stack

React · Vite · Tailwind · FastAPI · PostgreSQL · Scikit-learn

## Manual de usuario

Archivos en `docs/`:
- `01_Manual_Usuario_MDNI.docx`
- `01_Manual_Usuario_MDNI.pdf`

Regenerar: `python docs/generar_manual_usuario.py`

## Hosting

Ver `DEPLOY_HOSTING.md` para despliegue en Render + Vercel.
