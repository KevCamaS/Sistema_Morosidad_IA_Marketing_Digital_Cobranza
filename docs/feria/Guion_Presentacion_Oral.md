# Guion de presentación oral

**Proyecto:** Sistema inteligente de predicción de morosidad tributaria con IA aplicada al marketing digital de cobranza y dashboard analítico  

**Duración sugerida:** 8–10 minutos (más 2–3 min de preguntas)  
**Público:** jurados / docentes de la VII Jornada  

**Credenciales de demo (si muestran el sistema en vivo):**  
`gerente.rentas` / `Rentas2026!`

---

## 0. Apertura (30–40 s)

Buenos días / buenas tardes.  
Somos el equipo [nombres]. Presentamos un prototipo académico que une **predicción de morosidad tributaria**, **dashboard analítico** y **campañas digitales de cobranza** asistidas por inteligencia artificial.

El objetivo no es solo clasificar riesgo, sino **actuar** sobre ese riesgo con mensajes segmentados y medibles.

---

## 1. Problemática (1–1,5 min)

En la gestión municipal de rentas, la morosidad tributaria genera:

- Pérdida de liquidez para servicios públicos.  
- Cobranza reactiva (se actúa cuando la deuda ya es alta).  
- Mensajes genéricos que no distinguen entre un contribuyente de alto riesgo y uno preventivo.  
- Dificultad para priorizar a quién contactar primero cuando el padrón es grande.

**Pregunta que responde el proyecto:**  
¿Cómo anticipar quién tiene mayor probabilidad de caer en mora y contactarlo con un mensaje adecuado, por el canal correcto, midiendo el resultado?

---

## 2. Objetivo general y específicos (45–60 s)

**Objetivo general:**  
Desarrollar un sistema inteligente que prediga el riesgo de morosidad tributaria y apoye campañas de cobranza digital personalizadas, con un dashboard para la toma de decisiones.

**Objetivos específicos (decir 3 o 4):**

1. Analizar y preparar datos de contribuyentes y deudas (ETL / Excel).  
2. Entrenar y aplicar un modelo de machine learning para clasificar riesgo ALTO, MEDIO y BAJO.  
3. Visualizar indicadores en un dashboard interactivo.  
4. Generar campañas segmentadas con mensajes personalizados y métricas de seguimiento.

---

## 3. Solución propuesta — visión general (1 min)

El flujo del sistema es:

1. **Entrada de datos** — carga de Excel de contribuyentes (o base de datos).  
2. **Predicción** — el modelo asigna probabilidad y nivel de riesgo.  
3. **Segmentación** — se filtra por riesgo (y opcionalmente zona).  
4. **Mensaje** — plantillas seguras o LLM (Groq) para personalizar el texto.  
5. **Medición** — indicadores de envío, apertura, respuesta y pago (en demo, métricas sintéticas académicas).

Arquitectura: **frontend React** + **API FastAPI** + **modelo scikit-learn**, con PostgreSQL opcional y modo demo sin base de datos.

---

## 4. Demostración en vivo (3–4 min)

> Orden recomendado en pantalla. Hablar mientras navegan.

### 4.1 Login y roles
- Ingresar como Gerente de Rentas.  
- Comentar que hay perfiles (Fiscalización, Recaudación, Coactivo) con permisos distintos.

### 4.2 Dashboard
- Mostrar KPIs globales y morosidad por zona.  
- Frase clave: *“Aquí se ve el panorama; no solo una tabla de deudas.”*

### 4.3 Predicciones
- Filtrar o señalar casos de riesgo **ALTO**.  
- Explicar: el modelo prioriza a quién atender primero.  
- Si preguntan por el modelo: Random Forest / clasificación supervisada sobre variables del padrón y deuda.

### 4.4 Cargar datos (opcional, 20 s)
- Indicar que el Excel de demostración está en `backend/data/datos_limpios_post_etl.xlsx`.  
- La vista **Cargar datos** alimenta el flujo de predicción.

### 4.5 Campañas IA (momento central)
1. Seleccionar nivel de riesgo (ej. ALTO).  
2. Generar campaña.  
3. Mostrar que **destinatarios y mensajes son distintos** (nombres reales del dataset + variantes de texto).  
4. Señalar métricas de la campaña (envíos, apertura, etc.).  

Frase clave: *“No es un mensaje único para todos: segmentamos por riesgo y personalizamos el contenido.”*

### 4.6 Cierre de demo
- Volver al dashboard o a la lista de campañas.  
- Recordar: prototipo académico con datos sintéticos / de demostración.

---

## 5. Resultados e impacto esperado (45–60 s)

- Priorización objetiva del riesgo de mora.  
- Reducción del esfuerzo de cobranza genérica.  
- Trazabilidad: se sabe a quién se contactó y con qué mensaje.  
- Base para escalar a canales reales (WhatsApp, SMS, correo) en un entorno productivo municipal.

En la evaluación académica medimos, además, coherencia del flujo, usabilidad del dashboard y viabilidad del módulo de campañas.

---

## 6. Limitaciones honestas (20–30 s)

- En modo demo no se requiere PostgreSQL; parte de la medición de campañas es **sintética** con fines académicos.  
- El LLM es opcional; sin clave Groq se usan plantillas éticas y seguras.  
- No sustituye la normativa de cobranza coactiva ni la decisión humana del funcionario.

---

## 7. Cierre (20–30 s)

En resumen: unimos **dato + predicción + acción de marketing digital de cobranza** en un solo prototipo, orientado a mejorar la recuperación tributaria de forma ética y medible.

Quedamos atentos a sus preguntas. Gracias.

---

## Preguntas frecuentes (respuestas cortas)

| Pregunta probable | Respuesta breve |
|-------------------|-----------------|
| ¿De dónde salen los datos? | Dataset de demostración / Excel post-ETL; en producción se conectaría a la BD municipal. |
| ¿Qué algoritmo usan? | Modelo de clasificación (Random Forest) serializado; predicción por API. |
| ¿Los mensajes los escribe una IA? | Opcional (Groq). Si no hay clave, plantillas variadas por nivel de riesgo. |
| ¿Está en producción municipal? | Es prototipo académico independiente; no es el sistema oficial de la municipalidad. |
| ¿Cómo lo desplegamos? | API en Render, interfaz en Vercel; ver `GUIA_DESPLIEGUE.md`. |
| ¿Qué pasa sin base de datos? | Modo demo: Excel + usuarios de prueba + campañas funcionales. |

---

## Reparto sugerido del equipo (opcional)

| Bloque | Quién |
|--------|--------|
| Apertura + problemática + objetivos | Integrante 1 |
| Solución + arquitectura breve | Integrante 2 |
| Demo dashboard + predicciones | Integrante 3 |
| Demo campañas IA + cierre | Integrante 4 |

Ajustar nombres según disponibilidad el día de la exposición.

---

## Checklist 5 minutos antes

- [ ] Sistema abierto (local o URL desplegada) y login probado  
- [ ] Campaña nueva lista para generar (evitar campañas viejas con mensajes repetidos)  
- [ ] PPT abierto en la diapositiva de portada  
- [ ] Excel de demo localizado si preguntan por carga  
- [ ] Este guion impreso o en segundo monitor  
