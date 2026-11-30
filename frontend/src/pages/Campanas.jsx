import { useCallback, useEffect, useMemo, useState } from 'react';
import ReactECharts from 'echarts-for-react';
import Button from '../components/ui/Button';
import { useChartTheme } from '../hooks/useChartTheme';
import api from '../api/client';

const RIESGOS = ['ALTO', 'MEDIO', 'BAJO'];

export default function Campanas() {
  const theme = useChartTheme();
  const [segmentos, setSegmentos] = useState(null);
  const [campanas, setCampanas] = useState([]);
  const [detalle, setDetalle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState('');
  const [nombre, setNombre] = useState('Campaña cobranza personalizada');
  const [niveles, setNiveles] = useState(['ALTO', 'MEDIO']);
  const [canal, setCanal] = useState('');
  const [limit, setLimit] = useState(30);
  const [useLlm, setUseLlm] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [seg, list] = await Promise.all([
        api.get('/api/campanas/segmentos'),
        api.get('/api/campanas'),
      ]);
      setSegmentos(seg);
      setCampanas(list.items || []);
    } catch (err) {
      setError(err?.message || 'No se pudo cargar el módulo de campañas');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const toggleNivel = (n) => {
    setNiveles((prev) => (prev.includes(n) ? prev.filter((x) => x !== n) : [...prev, n]));
  };

  const crear = async () => {
    if (!niveles.length) {
      setError('Seleccione al menos un nivel de riesgo');
      return;
    }
    setCreating(true);
    setError('');
    try {
      const created = await api.post('/api/campanas', {
        nombre,
        niveles,
        canal: canal || null,
        limit: Number(limit) || 30,
        use_llm: useLlm,
      });
      setDetalle(created);
      await load();
    } catch (err) {
      setError(err?.message || 'Error al crear campaña');
    } finally {
      setCreating(false);
    }
  };

  const openDetalle = async (id) => {
    try {
      const c = await api.get(`/api/campanas/${id}`);
      setDetalle(c);
    } catch (err) {
      setError(err?.message || 'No se pudo abrir la campaña');
    }
  };

  const riesgoOption = useMemo(() => {
    const data = segmentos?.por_riesgo || {};
    return {
      tooltip: { trigger: 'item' },
      series: [
        {
          type: 'pie',
          radius: ['42%', '70%'],
          data: RIESGOS.map((k) => ({
            name: k,
            value: data[k] || 0,
            itemStyle: {
              color: k === 'ALTO' ? '#E85D04' : k === 'MEDIO' ? '#C9A227' : '#2D6A4F',
            },
          })),
          label: { color: theme.text },
        },
      ],
    };
  }, [segmentos, theme.text]);

  const mapaOption = useMemo(() => {
    const pts = segmentos?.por_zona || [];
    return {
      tooltip: {
        trigger: 'item',
        formatter: (p) => `${p.data[3]}<br/>Contribuyentes: ${p.data[2]}`,
      },
      xAxis: { type: 'value', name: 'Lng', axisLabel: { color: theme.muted } },
      yAxis: { type: 'value', name: 'Lat', axisLabel: { color: theme.muted } },
      series: [
        {
          type: 'scatter',
          symbolSize: (val) => Math.max(12, Math.min(48, (val[2] || 1) * 1.8)),
          data: pts.map((z) => [z.lng, z.lat, z.contribuyentes, z.zona]),
          itemStyle: { color: '#00A8E8', opacity: 0.75 },
        },
      ],
      grid: { left: 48, right: 24, top: 24, bottom: 40 },
    };
  }, [segmentos, theme.muted]);

  const metricas = detalle?.metricas;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 className="text-xl font-semibold text-slate-800 dark:text-slate-100">
            Campañas IA de cobranza
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Segmentar por riesgo/zona → mensaje personalizado → medir (datos sintéticos de demo)
          </p>
        </div>
        <Button variant="secondary" onClick={load} disabled={loading}>
          Actualizar
        </Button>
      </div>

      {error && (
        <div className="rounded-lg border border-orange-300 bg-orange-50 px-4 py-3 text-sm text-orange-800 dark:border-orange-700 dark:bg-orange-950/40 dark:text-orange-200">
          {error}
        </div>
      )}

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">
            Segmentación por riesgo
          </h3>
          {loading ? (
            <p className="text-sm text-slate-400">Cargando…</p>
          ) : (
            <ReactECharts option={riesgoOption} style={{ height: 260 }} />
          )}
          <p className="mt-1 text-xs text-slate-500">
            Universo: {segmentos?.total ?? 0} contribuyentes con predicción
          </p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">
            Mapa analítico por zona (demo)
          </h3>
          {loading ? (
            <p className="text-sm text-slate-400">Cargando…</p>
          ) : (
            <ReactECharts option={mapaOption} style={{ height: 260 }} />
          )}
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h3 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
          Crear campaña
        </h3>
        <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-4">
          <label className="block text-sm md:col-span-2">
            <span className="mb-1 block text-slate-600 dark:text-slate-300">Nombre</span>
            <input
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-950"
              value={nombre}
              onChange={(e) => setNombre(e.target.value)}
            />
          </label>
          <label className="block text-sm">
            <span className="mb-1 block text-slate-600 dark:text-slate-300">Canal</span>
            <select
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-950"
              value={canal}
              onChange={(e) => setCanal(e.target.value)}
            >
              <option value="">Auto por riesgo</option>
              <option value="whatsapp">WhatsApp</option>
              <option value="sms">SMS</option>
              <option value="email">Email</option>
            </select>
          </label>
          <label className="block text-sm">
            <span className="mb-1 block text-slate-600 dark:text-slate-300">Límite</span>
            <input
              type="number"
              min={5}
              max={200}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-950"
              value={limit}
              onChange={(e) => setLimit(e.target.value)}
            />
          </label>
        </div>
        <div className="mt-3 flex flex-wrap items-center gap-3">
          {RIESGOS.map((n) => (
            <button
              key={n}
              type="button"
              onClick={() => toggleNivel(n)}
              className={`rounded-full px-3 py-1 text-xs font-semibold ${
                niveles.includes(n)
                  ? 'bg-sky-600 text-white'
                  : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'
              }`}
            >
              {n}
            </button>
          ))}
          <label className="ml-auto flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
            <input type="checkbox" checked={useLlm} onChange={(e) => setUseLlm(e.target.checked)} />
            Usar LLM si hay clave Groq (si no, plantillas seguras)
          </label>
          <Button onClick={crear} disabled={creating}>
            {creating ? 'Generando…' : 'Generar campaña'}
          </Button>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <h3 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
            Campañas recientes
          </h3>
          <ul className="space-y-2">
            {campanas.length === 0 && (
              <li className="text-sm text-slate-400">Aún no hay campañas. Genere la primera.</li>
            )}
            {campanas.map((c) => (
              <li key={c.id}>
                <button
                  type="button"
                  onClick={() => openDetalle(c.id)}
                  className="flex w-full items-center justify-between rounded-lg border border-slate-100 px-3 py-2 text-left hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800/60"
                >
                  <span>
                    <span className="block font-medium text-slate-800 dark:text-slate-100">{c.nombre}</span>
                    <span className="text-xs text-slate-500">
                      {c.total_destinatarios} destinatarios · apertura {c.metricas?.tasa_apertura_pct ?? 0}%
                    </span>
                  </span>
                  <span className="text-xs text-sky-600">{c.id}</span>
                </button>
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <h3 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
            Detalle / medición
          </h3>
          {!detalle && <p className="text-sm text-slate-400">Seleccione o cree una campaña.</p>}
          {detalle && (
            <div className="space-y-3">
              <div>
                <p className="font-semibold text-slate-800 dark:text-slate-100">{detalle.nombre}</p>
                <p className="text-xs text-slate-500">ID {detalle.id}</p>
              </div>
              {metricas && (
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <div className="rounded-lg bg-slate-50 p-2 dark:bg-slate-800">Enviados: {metricas.enviados}</div>
                  <div className="rounded-lg bg-slate-50 p-2 dark:bg-slate-800">
                    Apertura: {metricas.tasa_apertura_pct}%
                  </div>
                  <div className="rounded-lg bg-slate-50 p-2 dark:bg-slate-800">
                    Respuesta: {metricas.tasa_respuesta_pct}%
                  </div>
                  <div className="rounded-lg bg-slate-50 p-2 dark:bg-slate-800">
                    Pago: {metricas.tasa_conversion_pago_pct}%
                  </div>
                </div>
              )}
              <div className="max-h-64 overflow-auto rounded-lg border border-slate-100 dark:border-slate-800">
                <table className="min-w-full text-left text-xs">
                  <thead className="bg-slate-50 dark:bg-slate-800">
                    <tr>
                      <th className="px-2 py-1">Nombre</th>
                      <th className="px-2 py-1">Riesgo</th>
                      <th className="px-2 py-1">Canal</th>
                      <th className="px-2 py-1">Mensaje</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(detalle.destinatarios || []).slice(0, 25).map((d, idx) => (
                      <tr key={idx} className="border-t border-slate-100 dark:border-slate-800">
                        <td className="px-2 py-1">{d.nombre}</td>
                        <td className="px-2 py-1">{d.nivel_riesgo}</td>
                        <td className="px-2 py-1">{d.canal}</td>
                        <td className="max-w-xs truncate px-2 py-1" title={d.mensaje}>
                          {d.mensaje}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className="text-[11px] text-slate-400">{metricas?.nota}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
