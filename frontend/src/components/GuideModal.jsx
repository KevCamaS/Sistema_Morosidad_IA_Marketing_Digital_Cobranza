import { useEffect, useRef } from 'react';
import Button from './ui/Button';

const GUIDE_SECTIONS = [
  {
    id: 'dashboard',
    title: 'Dashboard',
    icon: '📊',
    steps: [
      'Revise los indicadores principales: total de contribuyentes, morosos y tasa de morosidad.',
      'Analice el gráfico de morosidad por zona para identificar sectores críticos del distrito.',
      'Consulte la distribución de registros al día vs. morosos según su rol asignado.',
      'Los usuarios de Coactivo ven solo zonas con tasa de morosidad igual o superior al 50%.',
    ],
  },
  {
    id: 'predicciones',
    title: 'Predicciones ML',
    icon: '⚠️',
    steps: [
      'Visualice el mapa de calor que cruza zona del contribuyente con nivel de riesgo predicho.',
      'Filtre la tabla por nivel de riesgo: alto, medio o bajo.',
      'Priorice contribuyentes con probabilidad alta para acciones de fiscalización o coactivo.',
      'El área Coactivo recibe automáticamente solo predicciones de riesgo ALTO.',
    ],
  },
  {
    id: 'cargar-datos',
    title: 'Carga de datos Excel',
    icon: '📤',
    steps: [
      'Prepare el archivo Excel con el formato definido en el ETL (Actividad 10).',
      'Arrastre el archivo .xlsx o .xls al área de carga (máximo 25 MB).',
      'Confirme la carga; el sistema procesará los registros en el backend.',
      'Tras una carga exitosa, actualice el dashboard para ver los nuevos indicadores.',
    ],
  },
  {
    id: 'contribuyentes',
    title: 'Contribuyentes',
    icon: '👥',
    steps: [
      'Busque contribuyentes por nombre, DNI/RUC, zona o tipo de predio.',
      'Revise el estado de deuda y datos catastrales de cada registro.',
      'Use la información para cruce con predicciones y gestión de cobranza.',
      'Los resultados se paginan automáticamente desde la API del sistema.',
    ],
  },
  {
    id: 'general',
    title: 'Acceso y seguridad',
    icon: '🔐',
    steps: [
      'Cada usuario accede únicamente a los módulos autorizados para su perfil.',
      'El menú lateral muestra solo las secciones disponibles según su cuenta.',
      'Cierre sesión al terminar usando el botón «Cerrar sesión» en la barra lateral.',
      'Ante credenciales incorrectas o sesión expirada, vuelva a iniciar sesión.',
    ],
  },
];

export default function GuideModal({ open, onClose }) {
  const dialogRef = useRef(null);

  useEffect(() => {
    if (!open) return undefined;

    function handleKey(e) {
      if (e.key === 'Escape') onClose();
    }

    document.addEventListener('keydown', handleKey);
    document.body.style.overflow = 'hidden';
    dialogRef.current?.focus();

    return () => {
      document.removeEventListener('keydown', handleKey);
      document.body.style.overflow = '';
    };
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-end sm:items-center justify-center p-0 sm:p-4"
      role="presentation"
    >
      <button
        type="button"
        className="absolute inset-0 bg-mdni-navy/60 backdrop-blur-sm"
        aria-label="Cerrar guía"
        onClick={onClose}
      />

      <div
        ref={dialogRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="guide-title"
        tabIndex={-1}
        className="relative w-full sm:max-w-2xl max-h-[90vh] overflow-y-auto scrollbar-thin
          bg-white dark:bg-mdni-navy-light rounded-t-2xl sm:rounded-2xl shadow-2xl safe-bottom"
      >
        <div className="sticky top-0 bg-gradient-to-r from-mdni-celeste to-mdni-celeste-light px-5 py-4 rounded-t-2xl sm:rounded-t-2xl">
          <div className="flex items-start justify-between gap-3">
            <div>
              <h2 id="guide-title" className="text-lg font-bold text-white">
                Guía de uso del sistema
              </h2>
              <p className="text-sm text-white/85 mt-0.5">
                Sistema MDNI — Morosidad Tributaria
              </p>
            </div>
            <button
              type="button"
              onClick={onClose}
              className="text-white/90 hover:text-white text-xl leading-none p-1"
              aria-label="Cerrar"
            >
              ×
            </button>
          </div>
        </div>

        <div className="p-5 space-y-5">
          {GUIDE_SECTIONS.map((section) => (
            <section key={section.id} className="card !p-4 !bg-mdni-surface dark:!bg-mdni-navy/60">
              <h3 className="flex items-center gap-2 text-sm font-bold text-mdni-navy dark:text-white mb-3">
                <span aria-hidden="true">{section.icon}</span>
                {section.title}
              </h3>
              <ol className="space-y-2">
                {section.steps.map((step, idx) => (
                  <li key={step} className="flex gap-3 text-sm text-mdni-navy/80 dark:text-white/80">
                    <span
                      className="shrink-0 w-6 h-6 rounded-full bg-mdni-celeste/15 text-mdni-celeste
                        text-xs font-bold flex items-center justify-center"
                      aria-hidden="true"
                    >
                      {idx + 1}
                    </span>
                    <span>{step}</span>
                  </li>
                ))}
              </ol>
            </section>
          ))}
        </div>

        <div className="sticky bottom-0 bg-white dark:bg-mdni-navy-light border-t border-mdni-surface dark:border-white/10 px-5 py-4 flex justify-end">
          <Button variant="secondary" onClick={onClose}>
            Entendido
          </Button>
        </div>
      </div>
    </div>
  );
}
