import { useRef, useState } from 'react';
import api, { ApiError } from '../api/client';
import Button from '../components/ui/Button';

const ACCEPTED_TYPES = [
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  'application/vnd.ms-excel',
];

export default function ImportExcel() {
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  function validateFile(selected) {
    if (!selected) return false;
    const ext = selected.name.split('.').pop()?.toLowerCase();
    if (!['xlsx', 'xls'].includes(ext) && !ACCEPTED_TYPES.includes(selected.type)) {
      setError('Solo se aceptan archivos Excel (.xlsx, .xls).');
      return false;
    }
    if (selected.size > 25 * 1024 * 1024) {
      setError('El archivo no debe superar 25 MB.');
      return false;
    }
    return true;
  }

  function handleFileSelect(selected) {
    setError(null);
    setResult(null);
    if (!validateFile(selected)) {
      setFile(null);
      return;
    }
    setFile(selected);
  }

  function handleDrop(e) {
    e.preventDefault();
    setDragOver(false);
    handleFileSelect(e.dataTransfer.files?.[0]);
  }

  async function handleUpload() {
    if (!file) {
      setError('Seleccione un archivo Excel antes de cargar.');
      return;
    }

    setUploading(true);
    setError(null);
    setResult(null);

    try {
      const started = await api.upload('/api/upload', file);
      if (started?.estado === 'EN_PROCESO') {
        const finished = await pollUploadStatus();
        if (finished.estado === 'ERROR') {
          throw new ApiError(finished.error || finished.mensaje || 'Error al procesar el archivo', 500, finished);
        }
        setResult(finished);
      } else {
        setResult(started);
      }
      setFile(null);
      if (inputRef.current) inputRef.current.value = '';
    } catch (err) {
      if (err instanceof ApiError) {
        setError(typeof err.data === 'string' ? err.data : err.message);
      } else {
        setError('No se pudo conectar con el servidor. Verifique que el backend esté activo.');
      }
    } finally {
      setUploading(false);
    }
  }

  async function pollUploadStatus() {
    const deadline = Date.now() + 8 * 60 * 1000;
    while (Date.now() < deadline) {
      await new Promise((r) => setTimeout(r, 2500));
      const status = await api.get('/api/upload/estado');
      if (status?.estado === 'COMPLETADO' || status?.estado === 'ERROR') {
        return status;
      }
    }
    throw new ApiError(
      'La carga sigue en proceso. Espere 1 minuto y recargue Predicciones; si no aparecen datos, intente de nuevo.',
      0,
      null,
    );
  }

  function handleClear() {
    setFile(null);
    setError(null);
    setResult(null);
    if (inputRef.current) inputRef.current.value = '';
  }

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div className="card">
        <div className="card-title">
          Importar datos desde Excel
          <span className="text-mdni-celeste" aria-hidden="true">📤</span>
        </div>
        <p className="text-sm text-muted mb-4">
          Cargue el archivo Excel con registros de pago y morosidad proporcionado por la municipalidad.
          Tras procesar los datos, el sistema actualizará la base de datos y ejecutará las predicciones
          de morosidad de forma automática.
        </p>

        <div
          role="button"
          tabIndex={0}
          aria-label="Zona para arrastrar o seleccionar archivo Excel"
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
          onClick={() => inputRef.current?.click()}
          onKeyDown={(e) => e.key === 'Enter' && inputRef.current?.click()}
          className={[
            'border-2 border-dashed rounded-xl p-8 sm:p-10 text-center cursor-pointer transition-all',
            dragOver
              ? 'border-mdni-celeste bg-mdni-celeste/5 scale-[1.01]'
              : 'border-mdni-celeste/30 hover:border-mdni-celeste hover:bg-mdni-surface dark:hover:bg-white/5',
          ].join(' ')}
        >
          <input
            ref={inputRef}
            type="file"
            accept=".xlsx,.xls"
            className="hidden"
            aria-hidden="true"
            onChange={(e) => handleFileSelect(e.target.files?.[0])}
          />
          <div className="text-4xl mb-3" aria-hidden="true">📁</div>
          <p className="text-sm font-semibold text-mdni-navy dark:text-white">
            Arrastre un archivo aquí o haga clic para seleccionar
          </p>
          <p className="text-xs text-muted mt-1">Formatos: .xlsx, .xls · Máx. 25 MB · Archivos grandes pueden tardar 1–3 min</p>
        </div>

        {file && (
          <div className="mt-4 flex items-center justify-between bg-mdni-celeste/5 border border-mdni-celeste/20 rounded-lg px-4 py-3">
            <div className="flex items-center gap-2 text-sm min-w-0">
              <span aria-hidden="true">📄</span>
              <span className="font-medium text-mdni-navy dark:text-white truncate">{file.name}</span>
              <span className="text-muted shrink-0">
                ({(file.size / 1024).toFixed(1)} KB)
              </span>
            </div>
            <button
              type="button"
              onClick={() => { setFile(null); if (inputRef.current) inputRef.current.value = ''; }}
              className="text-xs text-muted hover:text-red-500 dark:hover:text-red-400 shrink-0 ml-2"
              aria-label="Quitar archivo seleccionado"
            >
              Quitar
            </button>
          </div>
        )}

        <div className="mt-4 flex flex-wrap gap-2">
          <Button
            variant="primary"
            icon="⬆️"
            onClick={handleUpload}
            disabled={!file}
            loading={uploading}
          >
            {uploading ? 'Procesando archivo grande… no cierre esta pantalla' : 'Cargar archivo'}
          </Button>
          <Button variant="outline" onClick={handleClear}>
            Limpiar
          </Button>
        </div>
      </div>

      {error && (
        <div className="card border-red-200 bg-red-50 dark:bg-red-950/30 dark:border-red-800" role="alert">
          <p className="text-sm text-red-700 dark:text-red-300 font-semibold">Error en la carga</p>
          <p className="text-sm text-red-600 dark:text-red-400 mt-1">{error}</p>
        </div>
      )}

      {result && (
        <div className={`card space-y-3 ${result.carga_bd?.estado === 'ERROR' ? 'border-red-200 bg-red-50 dark:bg-red-950/30 dark:border-red-800' : 'border-mdni-verde/30 bg-mdni-verde/5 dark:bg-mdni-verde/10'}`}>
          <p className={`text-sm font-semibold ${result.carga_bd?.estado === 'ERROR' ? 'text-red-700 dark:text-red-300' : 'text-mdni-verde dark:text-mdni-verde-light'}`}>
            {result.carga_bd?.estado === 'ERROR' ? '⚠ El Excel se procesó, pero la base de datos NO se actualizó' : '✓ Carga completada'}
          </p>

          {result.carga_bd?.detalle && result.carga_bd?.estado === 'ERROR' && (
            <p className="text-sm text-red-600 dark:text-red-400">{result.carga_bd.detalle}</p>
          )}

          {result.calidad_post_etl && (
            <p className="text-sm text-mdni-navy/70 dark:text-white/70">
              {result.calidad_post_etl.contribuyentes_salida?.toLocaleString('es-PE')} contribuyentes ·{' '}
              {result.calidad_post_etl.deuda_salida?.toLocaleString('es-PE')} registros de deuda · Morosidad{' '}
              {result.calidad_post_etl.tasa_morosidad_pct}%
            </p>
          )}

          {result.predicciones?.total_predicciones != null && (
            <p className="text-sm text-mdni-navy dark:text-white">
              <strong>Predicciones generadas automáticamente:</strong>{' '}
              {result.predicciones.total_predicciones.toLocaleString('es-PE')} (
              Alto: {result.predicciones.distribucion_riesgo?.ALTO ?? 0} · Medio:{' '}
              {result.predicciones.distribucion_riesgo?.MEDIO ?? 0} · Bajo:{' '}
              {result.predicciones.distribucion_riesgo?.BAJO ?? 0})
            </p>
          )}

          {result.predicciones?.detalle && (
            <p className="text-sm text-amber-700 dark:text-amber-300">
              Predicciones: {result.predicciones.detalle}
            </p>
          )}

          {result.carga_bd?.contribuyentes != null && (
            <p className="text-xs text-muted">
              Base de datos actualizada: {result.carga_bd.contribuyentes.toLocaleString('es-PE')} contribuyentes,{' '}
              {result.carga_bd.deuda?.toLocaleString('es-PE')} deudas.
            </p>
          )}
        </div>
      )}

      <div className="card">
        <div className="card-title">Instrucciones</div>
        <ul className="text-sm text-muted space-y-2 list-none">
          <li className="flex gap-2">
            <span className="text-mdni-celeste font-bold">1.</span>
            El archivo debe contener las columnas definidas en el ETL (Actividad 10).
          </li>
          <li className="flex gap-2">
            <span className="text-mdni-celeste font-bold">2.</span>
            Tras la carga exitosa, el sistema limpia los datos (ETL), los guarda en PostgreSQL y ejecuta
            el modelo ML para generar predicciones de morosidad automáticamente.
          </li>
          <li className="flex gap-2">
            <span className="text-mdni-celeste font-bold">3.</span>
            Solo el Gerente del Área de Rentas puede importar datos desde este módulo.
          </li>
          <li className="flex gap-2">
            <span className="text-mdni-celeste font-bold">4.</span>
            Consulte el historial de cargas en Administración → Historial de cargas.
          </li>
        </ul>
      </div>
    </div>
  );
}
