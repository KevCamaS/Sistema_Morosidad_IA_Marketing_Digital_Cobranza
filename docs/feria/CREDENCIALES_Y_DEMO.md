# Demo lista para feria

## Arranque rápido

Doble clic en `INICIAR_DEMO_FERIA.bat` (raíz del proyecto) o:

```powershell
cd "D:\Kevcs\Documentos\Kevin Docs\Sistema_Morosidad_IA_Marketing_Digital_Cobranza\backend"
python -m uvicorn main:app --host 127.0.0.1 --port 8000

# otra terminal
cd "..\frontend"
npm run dev
```

Abrir: http://127.0.0.1:5173

## Credenciales (modo demo sin PostgreSQL)

| Usuario | Clave | Rol |
|---------|-------|-----|
| `gerente.rentas` | `Rentas2026!` | Gerente (todo + campañas) |
| `fiscalizacion` | `Fiscal2026!` | Fiscalización |
| `recaudacion` | `Recaud2026!` | Recaudación + campañas |
| `coactivo` | `Coactivo2026!` | Coactivo |

Sin PostgreSQL el sistema usa Excel sintético/limpio + predicciones en memoria + login demo. Es válido para la feria.

## Qué mostrar en el stand

1. **Dashboard** — KPIs y morosidad por zona  
2. **Predicciones** — riesgo ALTO/MEDIO/BAJO (ML)  
3. **Campañas IA** — segmentar → mensajes personalizados → métricas sintéticas  
4. Mapa analítico por zona (demo en Campañas)

## LLM opcional (Groq gratis)

1. Crear clave en https://console.groq.com/keys  
2. En `backend/.env`: `GROQ_API_KEY=tu_clave`  
3. Reiniciar API. Si no hay clave, se usan plantillas seguras (el módulo igual funciona).

## Formatos de inscripción

Ver `docs/feria/README_ENTREGA.md`  
Copias en Descargas: `Feria_DOC_...docx` y `Feria_PPT_...pptx`  
**Completar solo el nombre del docente** antes de entregar.
