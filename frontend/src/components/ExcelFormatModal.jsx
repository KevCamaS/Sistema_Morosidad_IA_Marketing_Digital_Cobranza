import { useEffect, useRef } from 'react';
import Button from './ui/Button';

const CONTRIBUYENTES_COLS = [
  'id',
  'dni_ruc',
  'nombre_contribuyente',
  'tipo_contribuyente',
  'zona',
  'direccion',
  'tipo_predio',
  'valor_autoavaluo',
  'n_predios',
  'telefono',
];

const DEUDA_COLS = [
  'id_reg',
  'id_contrib',
  'anio',
  'impuesto_predial',
  'arbitrios',
  'total_obligacion',
  'estado_pago',
  'monto_pagado',
  'deuda_pendiente',
  'interes_mora',
  'deuda_total',
  'fecha_pago',
  'n_notificaciones',
  'es_moroso',
];

export default function ExcelFormatModal({ open, onClose }) {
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
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center p-0 sm:p-4" role="presentation">
      <button
        type="button"
        className="absolute inset-0 bg-mdni-navy/60 backdrop-blur-sm"
        aria-label="Cerrar formato Excel"
        onClick={onClose}
      />

      <div
        ref={dialogRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="excel-format-title"
        tabIndex={-1}
        className="relative w-full sm:max-w-3xl max-h-[90vh] overflow-y-auto scrollbar-thin
          bg-white dark:bg-mdni-navy-light rounded-t-2xl sm:rounded-2xl shadow-2xl safe-bottom"
      >
        <div className="sticky top-0 bg-gradient-to-r from-mdni-celeste to-mdni-celeste-light px-5 py-4 rounded-t-2xl sm:rounded-t-2xl">
          <div className="flex items-start justify-between gap-3">
            <div>
              <h2 id="excel-format-title" className="text-lg font-bold text-white">
                Estructura obligatoria del Excel
              </h2>
              <p className="text-sm text-white/90 mt-0.5">Aplicable para todos los usuarios del sistema</p>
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
          <section className="card !p-4">
            <h3 className="text-sm font-bold text-mdni-navy dark:text-white mb-2">Reglas generales</h3>
            <ul className="space-y-1.5 text-sm text-mdni-navy/80 dark:text-white/80">
              <li>Use archivo `.xlsx` o `.xls` con tamaño máximo de 25 MB.</li>
              <li>El archivo debe tener exactamente 2 hojas: `contribuyentes` y `deuda_tributaria`.</li>
              <li>No cambie nombres de columnas; respete mayúsculas/minúsculas según este formato.</li>
              <li>Puede incluir columnas extra, pero no elimine las columnas mínimas obligatorias.</li>
            </ul>
          </section>

          <section className="card !p-4">
            <h3 className="text-sm font-bold text-mdni-navy dark:text-white mb-2">Hoja: contribuyentes</h3>
            <p className="text-xs text-mdni-navy/65 dark:text-white/65 mb-3">Columnas mínimas requeridas:</p>
            <div className="flex flex-wrap gap-2">
              {CONTRIBUYENTES_COLS.map((col) => (
                <span key={col} className="px-2 py-1 rounded-md text-xs bg-mdni-celeste/12 text-mdni-navy dark:text-white">
                  {col}
                </span>
              ))}
            </div>
          </section>

          <section className="card !p-4">
            <h3 className="text-sm font-bold text-mdni-navy dark:text-white mb-2">Hoja: deuda_tributaria</h3>
            <p className="text-xs text-mdni-navy/65 dark:text-white/65 mb-3">Columnas mínimas requeridas:</p>
            <div className="flex flex-wrap gap-2">
              {DEUDA_COLS.map((col) => (
                <span key={col} className="px-2 py-1 rounded-md text-xs bg-mdni-celeste/12 text-mdni-navy dark:text-white">
                  {col}
                </span>
              ))}
            </div>
          </section>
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
