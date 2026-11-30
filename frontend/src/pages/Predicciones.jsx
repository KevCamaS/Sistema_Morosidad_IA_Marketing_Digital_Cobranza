import { useCallback, useEffect, useMemo, useState } from 'react';
import ReactECharts from 'echarts-for-react';
import RiskBadge from '../components/RiskBadge';
import Button from '../components/ui/Button';
import { useAuth } from '../context/AuthContext';
import { useChartTheme, truncateLabel } from '../hooks/useChartTheme';
import api from '../api/client';

const RIESGO_META = {
  alto: { label: 'Alto', color: '#E85D04', bg: 'from-orange-500/20 to-red-500/10', icon: '🔴' },
  medio: { label: 'Medio', color: '#C9A227', bg: 'from-amber-400/20 to-yellow-500/10', icon: '🟡' },
  bajo: { label: 'Bajo', color: '#2D6A4F', bg: 'from-emerald-500/20 to-green-500/10', icon: '🟢' },
};

function normalizeRiesgo(nivel) {
  const v = (nivel || '').toLowerCase();
  if (v === 'alto' || v === 'high') return 'alto';
  if (v === 'medio' || v === 'medium') return 'medio';
  return 'bajo';
}

function mapPrediccion(row) {
  return {
    id: row.id,
    contribuyente_id: row.contribuyente_id,
    contribuyente: row.contribuyente || row.nombre_contribuyente || `Contribuyente #${row.contribuyente_id}`,
    dni: row.dni_ruc || row.dni || '—',
    zona: row.zona || 'Sin zona',
    probabilidad: row.probabilidad ?? 0,
    riesgo: normalizeRiesgo(row.nivel_riesgo || row.riesgo),
    deuda: row.deuda_total ?? row.deuda ?? 0,
    modelo: row.modelo_version,
    fecha: row.fecha_prediccion,
  };
}

function buildResumenFallback(items, total) {
  const distribucion = { ALTO: 0, MEDIO: 0, BAJO: 0 };
  const zonaMap = {};
  items.forEach((row) => {
    const p = mapPrediccion(row);
    const key = (row.nivel_riesgo || p.riesgo || 'BAJO').toUpperCase();
    if (key in distribucion) distribucion[key] += 1;
    const zona = p.zona || 'Sin zona';
    const zkey = `${zona}|${key}`;
    zonaMap[zkey] = (zonaMap[zkey] || 0) + 1;
  });
  const por_zona = Object.entries(zonaMap).map(([k, cantidad]) => {
    const [zona, nivel_riesgo] = k.split('|');
    return { zona, nivel_riesgo, cantidad };
  }).sort((a, b) => b.cantidad - a.cantidad);

  const top_alto = items
    .map(mapPrediccion)
    .filter((p) => p.riesgo === 'alto')
    .sort((a, b) => b.probabilidad - a.probabilidad)
    .slice(0, 8)
    .map((p) => ({
      id: p.id,
      contribuyente: p.contribuyente,
      dni_ruc: p.dni,
      zona: p.zona,
      probabilidad: p.probabilidad,
      deuda_total: p.deuda,
    }));

  return { total, distribucion, por_zona, top_alto, modelo: items[0]?.modelo_version, fecha_ultima: items[0]?.fecha_prediccion };
}

async function fetchResumen() {
  try {
    return await api.get('/api/predicciones/resumen');
  } catch (err) {
    if (err?.status !== 404 && err?.status !== 401) throw err;
    const sample = await api.get('/api/predicciones?page=1&page_size=500');
    return buildResumenFallback(sample.items || [], sample.total ?? 0);
  }
}

function ProbBar({ value, riesgo }) {
  const pct = Math.round((value ?? 0) * 100);
  const color = RIESGO_META[riesgo]?.color || '#00A8E8';
  return (
    <div className="flex items-center gap-2 min-w-[7rem]">
      <div className="flex-1 h-2 rounded-full bg-mdni-navy/10 dark:bg-white/10 overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-500"
          style={{ width: `${pct}%`, backgroundColor: color }}
        />
      </div>
      <span className="text-xs font-bold tabular-nums w-9 text-right" style={{ color }}>
        {pct}%
      </span>
    </div>
  );
}

function KpiCard({ riesgo, count, total, chartTheme }) {
  const meta = RIESGO_META[riesgo];
  const pct = total > 0 ? ((count / total) * 100).toFixed(1) : '0';
  return (
    <div
      className={`relative overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-br ${meta.bg} p-5 shadow-sm`}
    >
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-mdni-navy/50 dark:text-white/50">
            Riesgo {meta.label}
          </p>
          <p className="text-3xl font-bold mt-1 text-mdni-navy dark:text-white tabular-nums">
            {count.toLocaleString('es-PE')}
          </p>
          <p className="text-xs text-mdni-navy/60 dark:text-white/60 mt-1">{pct}% del total</p>
        </div>
        <span className="text-2xl" aria-hidden="true">{meta.icon}</span>
      </div>
      <div
        className="absolute -right-4 -bottom-4 w-24 h-24 rounded-full opacity-20"
        style={{ backgroundColor: meta.color }}
      />
    </div>
  );
}

export default function Predicciones() {
  const { user } = useAuth();
  const chartTheme = useChartTheme();
  const [resumen, setResumen] = useState(null);
  const [predicciones, setPredicciones] = useState([]);
  const [total, setTotal] = useState(0);
  const [pages, setPages] = useState(1);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [ejecutando, setEjecutando] = useState(false);
  const [error, setError] = useState('');
  const [resultado, setResultado] = useState(null);
  const [filtroRiesgo, setFiltroRiesgo] = useState('todos');
  const [busqueda, setBusqueda] = useState('');
  const [exportando, setExportando] = useState('');
  const isCoactivo = user?.rol === 'COACTIVO';
  const puedeEjecutar = user?.rol === 'GERENTE_RENTAS' || user?.rol === 'FISCALIZACION';
  const pageSize = 15;

  useEffect(() => {
    if (isCoactivo) setFiltroRiesgo('alto');
  }, [isCoactivo]);

  const loadData = useCallback(async (pageNum = 1) => {
    setLoading(true);
    setError('');
    try {
      const listData = await api.get(`/api/predicciones?page=${pageNum}&page_size=${pageSize}`);
      const items = (listData.items || []).map(mapPrediccion);
      setPredicciones(items);
      setTotal(listData.total ?? items.length);
      setPages(listData.pages ?? 1);
      setPage(pageNum);

      const resData = await fetchResumen();
      setResumen(resData);
    } catch (err) {
      setResumen(null);
      setError(typeof err?.message === 'string' ? err.message : 'No se pudieron cargar las predicciones.');
    } finally {
      setLoading(false);
    }
  }, [pageSize]);

  useEffect(() => {
    loadData(1);
  }, [loadData]);

  async function handleExport(format) {
    setExportando(format);
    setError('');
    try {
      const params = new URLSearchParams();
      if (filtroRiesgo !== 'todos') params.set('nivel_riesgo', filtroRiesgo.toUpperCase());
      const qs = params.toString();
      const paths = {
        pdf: '/api/predicciones/export/pdf',
        xlsx: '/api/predicciones/export/xlsx',
        csv: '/api/predicciones/export/csv',
      };
      const names = {
        pdf: 'informe_predicciones_morosidad.pdf',
        xlsx: 'predicciones_morosidad.xlsx',
        csv: 'predicciones_morosidad.csv',
      };
      await api.download(`${paths[format]}${qs ? `?${qs}` : ''}`, names[format]);
    } catch (err) {
      setError(typeof err?.message === 'string' ? err.message : 'No se pudo exportar el informe.');
    } finally {
      setExportando('');
    }
  }

  async function handleEjecutarModelo() {
    setEjecutando(true);
    setError('');
    setResultado(null);
    try {
      const data = await api.post('/api/predicciones/ejecutar');
      setResultado(data);
      if (data.distribucion_riesgo) {
        setResumen({
          total: data.total_predicciones,
          distribucion: data.distribucion_riesgo,
          por_zona: [],
          top_alto: [],
          modelo: data.modelo,
          fecha_ultima: new Date().toISOString(),
        });
      }
      await loadData(1);
    } catch (err) {
      setError(typeof err?.message === 'string' ? err.message : 'Error al ejecutar el modelo.');
    } finally {
      setEjecutando(false);
    }
  }

  const dist = resumen?.distribucion || { ALTO: 0, MEDIO: 0, BAJO: 0 };
  const totalResumen = resumen?.total || total;

  const heatmapOption = useMemo(() => {
    const porZona = resumen?.por_zona || [];
    const zonasSet = new Set(porZona.map((z) => z.zona));
    const zonas = [...zonasSet].slice(0, 12);
    if (zonas.length === 0) zonas.push('Sin zona');
    const riesgos = ['BAJO', 'MEDIO', 'ALTO'];
    const data = [];
    zonas.forEach((zona, zi) => {
      riesgos.forEach((riesgo, ri) => {
        const item = porZona.find((p) => p.zona === zona && p.nivel_riesgo === riesgo);
        data.push([ri, zi, item?.cantidad || 0]);
      });
    });
    const maxVal = Math.max(1, ...data.map((d) => d[2]));

    return {
      tooltip: {
        backgroundColor: chartTheme.tooltipBg,
        borderColor: chartTheme.tooltipBorder,
        textStyle: { color: chartTheme.text, fontSize: 12 },
        formatter: (params) => {
          const [ri, zi, val] = params.data;
          return `<strong>${zonas[zi]}</strong><br/>Riesgo ${riesgos[ri]}: <b>${val}</b> contribuyente(s)`;
        },
      },
      grid: { left: 8, right: 16, top: 8, bottom: 48, containLabel: true },
      xAxis: {
        type: 'category',
        data: ['Bajo', 'Medio', 'Alto'],
        axisLabel: { color: chartTheme.axis, fontSize: 11, fontWeight: 600 },
        splitArea: { show: true, areaStyle: { color: [chartTheme.split, 'transparent'] } },
      },
      yAxis: {
        type: 'category',
        data: zonas.map((z) => truncateLabel(z, 22)),
        axisLabel: { color: chartTheme.axis, fontSize: 10 },
        splitArea: { show: true },
      },
      visualMap: {
        min: 0,
        max: maxVal,
        calculable: false,
        orient: 'horizontal',
        left: 'center',
        bottom: 0,
        inRange: { color: ['#E8F4F8', '#D4B896', '#F48C06', '#E85D04'] },
        textStyle: { color: chartTheme.muted, fontSize: 10 },
        itemWidth: 12,
        itemHeight: 80,
      },
      series: [{
        type: 'heatmap',
        data,
        label: {
          show: true,
          fontSize: 11,
          fontWeight: 700,
          color: chartTheme.text,
          formatter: (p) => (p.data[2] > 0 ? p.data[2] : ''),
        },
        itemStyle: { borderColor: chartTheme.tooltipBg, borderWidth: 2, borderRadius: 4 },
        emphasis: { itemStyle: { shadowBlur: 8, shadowColor: 'rgba(0,0,0,0.2)' } },
      }],
    };
  }, [resumen, chartTheme]);

  const donutOption = useMemo(() => ({
    tooltip: {
      trigger: 'item',
      backgroundColor: chartTheme.tooltipBg,
      borderColor: chartTheme.tooltipBorder,
      textStyle: { color: chartTheme.text },
      formatter: '{b}: {c} ({d}%)',
    },
    color: ['#E85D04', '#C9A227', '#2D6A4F'],
    legend: {
      orient: 'vertical',
      right: 8,
      top: 'center',
      textStyle: { color: chartTheme.muted, fontSize: 11 },
    },
    series: [{
      type: 'pie',
      radius: ['48%', '72%'],
      center: ['38%', '50%'],
      avoidLabelOverlap: true,
      itemStyle: { borderRadius: 6, borderColor: chartTheme.tooltipBg, borderWidth: 3 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold', color: chartTheme.text } },
      data: [
        { name: 'Alto', value: dist.ALTO || 0 },
        { name: 'Medio', value: dist.MEDIO || 0 },
        { name: 'Bajo', value: dist.BAJO || 0 },
      ],
    }],
  }), [dist, chartTheme]);

  const filtradas = useMemo(() => {
    let rows = filtroRiesgo === 'todos'
      ? predicciones
      : predicciones.filter((p) => p.riesgo === filtroRiesgo);
    if (busqueda.trim()) {
      const q = busqueda.toLowerCase();
      rows = rows.filter(
        (p) =>
          p.contribuyente.toLowerCase().includes(q) ||
          p.dni.toLowerCase().includes(q) ||
          p.zona.toLowerCase().includes(q),
      );
    }
    return rows;
  }, [predicciones, filtroRiesgo, busqueda]);

  if (loading && !resumen) {
    return (
      <div className="page-loading">
        <div className="page-loading-spinner" />
        <span>Cargando predicciones…</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Hero */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-mdni-navy via-[#1a3a52] to-mdni-celeste/80 p-6 sm:p-8 text-white shadow-lg">
        <div className="relative z-10 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div>
            <p className="text-xs font-semibold uppercase tracking-widest text-white/60">Inteligencia predictiva</p>
            <h1 className="text-2xl sm:text-3xl font-bold mt-1">Predicciones de morosidad</h1>
            <p className="text-sm text-white/75 mt-2 max-w-xl">
              {totalResumen > 0
                ? `${totalResumen.toLocaleString('es-PE')} contribuyentes analizados con modelo ${resumen?.modelo || 'ML'}. Las predicciones se generan automáticamente al cargar datos (web o PostgreSQL).`
                : 'Sin predicciones aún. El sistema las generará automáticamente cuando detecte datos tributarios.'}
            </p>
            {resumen?.fecha_ultima && (
              <p className="text-xs text-white/50 mt-2">
                Última ejecución: {new Date(resumen.fecha_ultima).toLocaleString('es-PE')}
              </p>
            )}
          </div>
          {puedeEjecutar && (
            <Button
              variant="primary"
              icon="🤖"
              onClick={handleEjecutarModelo}
              loading={ejecutando}
              disabled={ejecutando}
              className="!bg-white !text-mdni-navy hover:!bg-white/90 shrink-0"
            >
              {ejecutando ? 'Recalculando…' : 'Recalcular modelo'}
            </Button>
          )}
        </div>
        {totalResumen > 0 && (
          <div className="relative z-10 flex flex-wrap gap-2 mt-4 pt-4 border-t border-white/10">
            <span className="text-xs text-white/60 self-center mr-1">Exportar informe:</span>
            {['pdf', 'xlsx', 'csv'].map((fmt) => (
              <Button
                key={fmt}
                variant="outline"
                size="sm"
                disabled={!!exportando}
                loading={exportando === fmt}
                onClick={() => handleExport(fmt)}
                className="!border-white/30 !text-white hover:!bg-white/10"
              >
                {fmt === 'pdf' ? '📄 PDF' : fmt === 'xlsx' ? '📊 Excel' : '📋 CSV'}
              </Button>
            ))}
          </div>
        )}
        <div className="absolute -right-8 -top-8 w-48 h-48 rounded-full bg-white/5" />
        <div className="absolute -right-4 -bottom-12 w-64 h-64 rounded-full bg-mdni-celeste/10" />
      </div>

      {isCoactivo && (
        <div className="rounded-xl border border-orange-300/40 bg-gradient-to-r from-orange-500/10 to-red-500/5 px-5 py-3">
          <p className="text-sm text-mdni-navy dark:text-white">
            <strong>Vista Coactivo:</strong> priorización de contribuyentes con riesgo <strong>ALTO</strong> para cobranza coactiva.
          </p>
        </div>
      )}

      {error && (
        <div className="card border-red-200 bg-red-50 dark:bg-red-950/30 dark:border-red-800" role="alert">
          <p className="text-sm text-red-700 dark:text-red-300">{error}</p>
        </div>
      )}

      {resultado && (
        <div className="card border-mdni-verde/30 bg-mdni-verde/5 dark:bg-mdni-verde/10">
          <p className="text-sm text-mdni-verde dark:text-mdni-verde-light font-semibold">
            ✓ Modelo recalculado — {resultado.total_predicciones?.toLocaleString('es-PE')} predicciones
          </p>
        </div>
      )}

      {/* KPIs */}
      {totalResumen > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <KpiCard riesgo="alto" count={dist.ALTO || 0} total={totalResumen} chartTheme={chartTheme} />
          <KpiCard riesgo="medio" count={dist.MEDIO || 0} total={totalResumen} chartTheme={chartTheme} />
          <KpiCard riesgo="bajo" count={dist.BAJO || 0} total={totalResumen} chartTheme={chartTheme} />
        </div>
      )}

      {/* Charts row */}
      {totalResumen > 0 && (
        <div className="grid grid-cols-1 xl:grid-cols-5 gap-4">
          <div className="card xl:col-span-3">
            <div className="card-title">
              Mapa de calor — zona × riesgo
              <span className="text-mdni-celeste" aria-hidden="true">🗺️</span>
            </div>
            <ReactECharts
              option={heatmapOption}
              style={{ height: Math.max(280, (resumen?.por_zona?.length ? 12 : 1) * 28 + 120) }}
              notMerge
            />
          </div>
          <div className="card xl:col-span-2">
            <div className="card-title">
              Distribución global
              <span className="text-mdni-camel" aria-hidden="true">📊</span>
            </div>
            <ReactECharts option={donutOption} style={{ height: 280 }} notMerge />
          </div>
        </div>
      )}

      {/* Top alto riesgo */}
      {resumen?.top_alto?.length > 0 && (
        <div>
          <h2 className="text-sm font-bold uppercase tracking-wider text-mdni-navy/50 dark:text-white/50 mb-3">
            Prioridad máxima — riesgo alto
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {resumen.top_alto.map((item, idx) => (
              <div
                key={item.id}
                className="card !p-4 border-l-4 border-l-mdni-naranja hover:shadow-md transition-shadow"
              >
                <div className="flex items-center gap-2 mb-2">
                  <span className="flex items-center justify-center w-6 h-6 rounded-full bg-mdni-naranja/15 text-xs font-bold text-mdni-naranja">
                    {idx + 1}
                  </span>
                  <RiskBadge level="alto" />
                </div>
                <p className="font-semibold text-sm text-mdni-navy dark:text-white line-clamp-2">
                  {item.contribuyente}
                </p>
                <p className="text-xs text-muted mt-1">{item.zona}</p>
                <div className="flex items-center justify-between mt-3">
                  <ProbBar value={item.probabilidad} riesgo="alto" />
                </div>
                {item.deuda_total > 0 && (
                  <p className="text-xs text-mdni-navy/50 dark:text-white/50 mt-2">
                    Deuda: S/ {item.deuda_total.toLocaleString('es-PE', { minimumFractionDigits: 2 })}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Table */}
      <div className="card">
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4 mb-5">
          <div>
            <div className="card-title mb-0">
              Detalle de predicciones
              <span className="text-mdni-naranja ml-2" aria-hidden="true">📋</span>
            </div>
            <p className="text-xs text-muted mt-1">
              Página {page} de {pages} · {total.toLocaleString('es-PE')} registros totales
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <input
              type="search"
              placeholder="Buscar nombre, DNI o zona…"
              value={busqueda}
              onChange={(e) => setBusqueda(e.target.value)}
              className="input-field !py-2 !w-full sm:!w-56"
            />
            <select
              id="filtro-riesgo"
              value={filtroRiesgo}
              onChange={(e) => setFiltroRiesgo(e.target.value)}
              className="input-field !py-2 !w-auto min-w-[10rem]"
              disabled={isCoactivo}
            >
              <option value="todos">Todos los riesgos</option>
              <option value="alto">Alto</option>
              <option value="medio">Medio</option>
              <option value="bajo">Bajo</option>
            </select>
          </div>
        </div>

        <div className="overflow-x-auto rounded-xl border border-mdni-navy/5 dark:border-white/10">
          <table className="w-full">
            <thead>
              <tr className="bg-mdni-surface/80 dark:bg-white/5">
                <th className="table-head table-cell text-left">Contribuyente</th>
                <th className="table-head table-cell text-left">DNI/RUC</th>
                <th className="table-head table-cell text-left">Zona</th>
                <th className="table-head table-cell text-right">Deuda (S/)</th>
                <th className="table-head table-cell text-left min-w-[9rem]">Probabilidad</th>
                <th className="table-head table-cell text-left">Riesgo</th>
              </tr>
            </thead>
            <tbody>
              {filtradas.map((row) => (
                <tr key={row.id} className="hover:bg-mdni-celeste/5 dark:hover:bg-white/5 transition-colors">
                  <td className="table-cell">
                    <p className="font-medium text-mdni-navy dark:text-white">{row.contribuyente}</p>
                  </td>
                  <td className="table-cell text-muted font-mono text-xs">{row.dni}</td>
                  <td className="table-cell">
                    <span className="inline-flex items-center gap-1 text-xs">
                      <span aria-hidden="true">📍</span>
                      {row.zona}
                    </span>
                  </td>
                  <td className="table-cell text-right tabular-nums text-sm">
                    {row.deuda > 0
                      ? row.deuda.toLocaleString('es-PE', { minimumFractionDigits: 2 })
                      : '—'}
                  </td>
                  <td className="table-cell">
                    <ProbBar value={row.probabilidad} riesgo={row.riesgo} />
                  </td>
                  <td className="table-cell">
                    <RiskBadge level={row.riesgo} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {filtradas.length === 0 && (
          <p className="text-sm text-muted text-center py-10">
            No hay predicciones para el filtro seleccionado.
          </p>
        )}

        {pages > 1 && !busqueda && filtroRiesgo === 'todos' && (
          <div className="flex items-center justify-center gap-3 mt-5">
            <Button
              variant="outline"
              size="sm"
              disabled={page <= 1 || loading}
              onClick={() => loadData(page - 1)}
            >
              ← Anterior
            </Button>
            <span className="text-sm text-muted tabular-nums">
              {page} / {pages}
            </span>
            <Button
              variant="outline"
              size="sm"
              disabled={page >= pages || loading}
              onClick={() => loadData(page + 1)}
            >
              Siguiente →
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}
