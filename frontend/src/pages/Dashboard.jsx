import { useEffect, useMemo, useState } from 'react';
import ReactECharts from 'echarts-for-react';
import KpiCard from '../components/KpiCard';
import RiskBadge from '../components/RiskBadge';
import { useAuth } from '../context/AuthContext';
import { getRoleLabel, getRoleWelcome } from '../config/roles';
import { truncateLabel, useChartTheme } from '../hooks/useChartTheme';
import api from '../api/client';

const CHART_COLORS = {
  celeste: '#00A8E8',
  celesteLight: '#4DC4F0',
  naranja: '#E85D04',
  naranjaLight: '#F48C06',
  camel: '#C9A227',
  verde: '#2D6A4F',
  verdeLight: '#40916C',
};

const PIE_COLORS = ['#00A8E8', '#E85D04', '#C9A227', '#2D6A4F', '#4DC4F0', '#F48C06', '#40916C', '#64748B'];

function zonaBarColor(pct) {
  if (pct >= 60) return CHART_COLORS.naranja;
  if (pct >= 35) return CHART_COLORS.camel;
  return CHART_COLORS.verde;
}

export default function Dashboard() {
  const { user } = useAuth();
  const theme = useChartTheme();
  const [kpis, setKpis] = useState(null);
  const [topPredicciones, setTopPredicciones] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filtroZona, setFiltroZona] = useState('');
  const [filtroTipo, setFiltroTipo] = useState('');

  const isCoactivo = user?.rol === 'COACTIVO';
  const canSeePredicciones = ['GERENTE_RENTAS', 'FISCALIZACION', 'COACTIVO'].includes(user?.rol);

  useEffect(() => {
    async function loadDashboard() {
      setLoading(true);
      setError('');
      try {
        const params = new URLSearchParams();
        if (filtroZona) params.set('zona', filtroZona);
        if (filtroTipo) params.set('tipo_contribuyente', filtroTipo);
        const qs = params.toString();
        const data = await api.get(`/api/dashboard/kpis${qs ? `?${qs}` : ''}`);
        setKpis(data);

        if (canSeePredicciones) {
          try {
            const pred = await api.get('/api/predicciones?page_size=5');
            setTopPredicciones(pred.items || []);
          } catch {
            setTopPredicciones([]);
          }
        }
      } catch {
        setError('No se pudieron cargar los indicadores. Verifique su sesión y el backend.');
      } finally {
        setLoading(false);
      }
    }
    loadDashboard();
  }, [canSeePredicciones, filtroZona, filtroTipo]);

  const porZona = useMemo(() => {
    if (!kpis?.por_zona) return [];
    return [...kpis.por_zona].sort((a, b) => b.tasa_morosidad_pct - a.tasa_morosidad_pct);
  }, [kpis]);

  const porTipo = useMemo(() => {
    if (!kpis?.por_tipo) return [];
    return [...kpis.por_tipo].sort((a, b) => b.tasa_morosidad_pct - a.tasa_morosidad_pct);
  }, [kpis]);

  const tendencias = useMemo(() => kpis?.tendencias_mensuales || [], [kpis]);

  const alDia = useMemo(() => {
    if (!kpis) return 0;
    return Math.max(0, (kpis.total_registros_deuda || 0) - (kpis.total_morosos || 0));
  }, [kpis]);

  const morosidadZonaOption = useMemo(() => {
    const rows = [...porZona].reverse();
    const useZoom = porZona.length > 7;
    const visiblePct = useZoom ? Math.min(100, (7 / porZona.length) * 100) : 100;

    return {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: theme.tooltipBg,
        borderColor: theme.tooltipBorder,
        textStyle: { color: theme.text, fontSize: 12 },
        formatter: (params) => {
          const p = params[0];
          const z = rows[p.dataIndex];
          return `<strong>${z?.zona ?? p.name}</strong><br/>Tasa: ${p.value}%<br/>Morosos: ${z?.morosos ?? 0} / ${z?.contribuyentes ?? 0}`;
        },
      },
      grid: {
        left: 8,
        right: useZoom ? 24 : 12,
        top: 16,
        bottom: 12,
        containLabel: true,
      },
      dataZoom: useZoom
        ? [
            { type: 'inside', yAxisIndex: 0, filterMode: 'none' },
            {
              type: 'slider',
              yAxisIndex: 0,
              width: 12,
              right: 2,
              start: 100 - visiblePct,
              end: 100,
              borderColor: theme.split,
              fillerColor: 'rgba(0,168,232,0.25)',
              handleStyle: { color: CHART_COLORS.celeste },
              textStyle: { color: theme.muted },
            },
          ]
        : undefined,
      xAxis: {
        type: 'value',
        max: 100,
        splitLine: { lineStyle: { color: theme.split } },
        axisLabel: { formatter: '{value}%', fontSize: 11, color: theme.axis },
      },
      yAxis: {
        type: 'category',
        data: rows.map((z) => truncateLabel(z.zona, 28)),
        axisLabel: {
          fontSize: 11,
          color: theme.text,
          width: 130,
          overflow: 'truncate',
        },
        axisTick: { show: false },
        axisLine: { lineStyle: { color: theme.split } },
      },
      series: [
        {
          type: 'bar',
          data: rows.map((z) => ({
            value: z.tasa_morosidad_pct,
            itemStyle: { color: zonaBarColor(z.tasa_morosidad_pct), borderRadius: [0, 6, 6, 0] },
          })),
          barMaxWidth: 22,
          barCategoryGap: '35%',
          label: {
            show: true,
            position: 'right',
            formatter: '{c}%',
            fontSize: 11,
            color: theme.text,
            distance: 6,
          },
        },
      ],
    };
  }, [porZona, theme]);

  const estadoPagoOption = useMemo(
    () => ({
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)',
        backgroundColor: theme.tooltipBg,
        borderColor: theme.tooltipBorder,
        textStyle: { color: theme.text },
      },
      legend: {
        orient: 'horizontal',
        bottom: 4,
        itemGap: 20,
        textStyle: { fontSize: 12, color: theme.text },
      },
      color: [CHART_COLORS.verde, CHART_COLORS.naranja],
      series: [
        {
          type: 'pie',
          radius: ['42%', '68%'],
          center: ['50%', '46%'],
          avoidLabelOverlap: true,
          itemStyle: { borderRadius: 8, borderColor: theme.tooltipBg, borderWidth: 3 },
          label: {
            show: true,
            formatter: '{b}\n{d}%',
            fontSize: 12,
            color: theme.text,
            lineHeight: 18,
          },
          labelLine: { length: 14, length2: 10, lineStyle: { color: theme.axis } },
          data: [
            { name: 'Al día', value: alDia },
            { name: 'Moroso', value: kpis?.total_morosos || 0 },
          ],
        },
      ],
    }),
    [kpis, alDia, theme],
  );

  const zonaDistribucionOption = useMemo(
    () => ({
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} contribuyentes ({d}%)',
        backgroundColor: theme.tooltipBg,
        borderColor: theme.tooltipBorder,
        textStyle: { color: theme.text },
      },
      legend: {
        type: 'scroll',
        orient: 'vertical',
        right: 0,
        top: 'middle',
        height: '85%',
        textStyle: { fontSize: 11, color: theme.text },
        pageTextStyle: { color: theme.muted },
        pageIconColor: CHART_COLORS.celeste,
        formatter: (name) => truncateLabel(name, 26),
      },
      color: PIE_COLORS,
      series: [
        {
          type: 'pie',
          radius: ['38%', '62%'],
          center: ['36%', '50%'],
          avoidLabelOverlap: true,
          itemStyle: { borderRadius: 6, borderColor: theme.tooltipBg, borderWidth: 2 },
          label: { show: false },
          emphasis: {
            label: { show: true, fontSize: 12, fontWeight: 'bold', color: theme.text },
          },
          data: porZona.map((z) => ({ name: z.zona, value: z.contribuyentes })),
        },
      ],
    }),
    [porZona, theme],
  );

  const tipoMorosidadOption = useMemo(() => {
    const rows = [...porTipo];
    return {
      tooltip: {
        trigger: 'axis',
        backgroundColor: theme.tooltipBg,
        borderColor: theme.tooltipBorder,
        textStyle: { color: theme.text },
        formatter: (params) => {
          const p = params[0];
          return `<strong>${p.name}</strong><br/>Tasa morosidad: ${p.value}%`;
        },
      },
      grid: { left: 8, right: 24, top: 16, bottom: 48, containLabel: true },
      xAxis: {
        type: 'category',
        data: rows.map((t) => truncateLabel(t.tipo, 18)),
        axisLabel: { color: theme.axis, fontSize: 10, rotate: rows.length > 4 ? 20 : 0 },
      },
      yAxis: {
        type: 'value',
        max: 100,
        axisLabel: { formatter: '{value}%', color: theme.axis, fontSize: 11 },
        splitLine: { lineStyle: { color: theme.split } },
      },
      series: [{
        type: 'bar',
        data: rows.map((t) => ({
          value: t.tasa_morosidad_pct,
          itemStyle: { color: zonaBarColor(t.tasa_morosidad_pct), borderRadius: [6, 6, 0, 0] },
        })),
        barMaxWidth: 40,
        label: { show: true, position: 'top', formatter: '{c}%', fontSize: 10, color: theme.text },
      }],
    };
  }, [porTipo, theme]);

  const tendenciasOption = useMemo(() => ({
    tooltip: {
      trigger: 'axis',
      backgroundColor: theme.tooltipBg,
      borderColor: theme.tooltipBorder,
      textStyle: { color: theme.text },
    },
    legend: {
      data: ['Tasa morosidad (%)', 'Morosos'],
      bottom: 0,
      textStyle: { color: theme.muted, fontSize: 11 },
    },
    grid: { left: 8, right: 16, top: 24, bottom: 56, containLabel: true },
    xAxis: {
      type: 'category',
      data: tendencias.map((t) => t.periodo),
      axisLabel: { color: theme.axis, fontSize: 10, rotate: tendencias.length > 8 ? 30 : 0 },
    },
    yAxis: [
      {
        type: 'value',
        name: '%',
        max: 100,
        axisLabel: { color: theme.axis, fontSize: 10 },
        splitLine: { lineStyle: { color: theme.split } },
      },
      {
        type: 'value',
        name: 'Morosos',
        axisLabel: { color: theme.axis, fontSize: 10 },
        splitLine: { show: false },
      },
    ],
    series: [
      {
        name: 'Tasa morosidad (%)',
        type: 'line',
        smooth: true,
        data: tendencias.map((t) => t.tasa_morosidad_pct),
        itemStyle: { color: CHART_COLORS.naranja },
        lineStyle: { width: 3 },
        areaStyle: { color: 'rgba(232, 93, 4, 0.12)' },
      },
      {
        name: 'Morosos',
        type: 'bar',
        yAxisIndex: 1,
        data: tendencias.map((t) => t.morosos),
        itemStyle: { color: CHART_COLORS.celeste, borderRadius: [4, 4, 0, 0] },
        barMaxWidth: 24,
      },
    ],
  }), [tendencias, theme]);

  if (loading) {
    return (
      <div className="page-loading">
        <div className="page-loading-spinner" />
        <span>Cargando panel…</span>
      </div>
    );
  }

  if (error || !kpis) {
    return (
      <div className="card border-red-200 bg-red-50 dark:bg-red-950/30 dark:border-red-800 text-red-700 dark:text-red-300 text-sm" role="alert">
        {error || 'Sin datos disponibles'}
      </div>
    );
  }

  const chartH = `${theme.chartHeight}px`;

  return (
    <div className="space-y-5">
      {isCoactivo && (
        <div className="card !py-3 !px-4 bg-mdni-naranja/5 dark:bg-mdni-naranja/10 border-mdni-naranja/20">
          <p className="text-sm text-mdni-navy dark:text-white/90">
            <strong>Vista Coactivo:</strong> zonas con tasa de morosidad ≥ 50%.
          </p>
        </div>
      )}

      <div className="card !py-4 !px-5 bg-gradient-to-r from-mdni-celeste/5 to-mdni-naranja/5 dark:from-mdni-celeste/10 dark:to-mdni-naranja/10 border-mdni-celeste/15">
        <p className="text-sm text-mdni-navy dark:text-white">
          Bienvenido, <strong>{user?.nombre_completo}</strong>
          {' · '}
          <span className="text-mdni-navy/60 dark:text-white/70">{getRoleLabel(user?.rol)}</span>
        </p>
        <p className="text-xs text-mdni-navy/55 dark:text-white/65 mt-1">{getRoleWelcome(user?.rol)}</p>
      </div>

      <div className="card !py-4 !px-5">
        <div className="flex flex-col sm:flex-row sm:items-end gap-3">
          <div className="flex-1">
            <p className="text-xs font-semibold uppercase tracking-wider text-mdni-navy/50 dark:text-white/50 mb-2">
              Filtros del dashboard
            </p>
            <div className="flex flex-wrap gap-2">
              <select
                className="input-field !py-2 !w-auto min-w-[10rem]"
                value={filtroZona}
                onChange={(e) => setFiltroZona(e.target.value)}
              >
                <option value="">Todas las zonas</option>
                {(kpis?.zonas_disponibles || []).map((z) => (
                  <option key={z} value={z}>{z}</option>
                ))}
              </select>
              <select
                className="input-field !py-2 !w-auto min-w-[10rem]"
                value={filtroTipo}
                onChange={(e) => setFiltroTipo(e.target.value)}
              >
                <option value="">Todos los tipos</option>
                {(kpis?.tipos_disponibles || []).map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
              {(filtroZona || filtroTipo) && (
                <button
                  type="button"
                  className="text-sm text-mdni-celeste hover:underline px-2"
                  onClick={() => { setFiltroZona(''); setFiltroTipo(''); }}
                >
                  Limpiar filtros
                </button>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard icon="👥" label="Total contribuyentes" value={(kpis.total_contribuyentes ?? 0).toLocaleString('es-PE')} sub="Registrados en el sistema" accent="celeste" />
        <KpiCard icon="⚠️" label="Tasa de morosidad" value={`${(kpis.tasa_morosidad_pct ?? 0).toFixed(1)}%`} sub={`${(kpis.total_morosos ?? 0).toLocaleString('es-PE')} registros morosos`} trend="down" accent="naranja" />
        <KpiCard icon="📋" label="Registros de deuda" value={(kpis.total_registros_deuda ?? 0).toLocaleString('es-PE')} sub="Total de obligaciones tributarias" accent="camel" />
        <KpiCard icon="✅" label="Registros al día" value={alDia.toLocaleString('es-PE')} sub="Sin morosidad registrada" trend="up" accent="verde" />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        <div className="card xl:col-span-7">
          <div className="card-title">
            Morosidad por zona del distrito
            <span className="text-xs font-normal text-mdni-navy/45 dark:text-white/50">
              {porZona.length} zonas · desplazar si hay más
            </span>
          </div>
          {porZona.length > 0 ? (
            <ReactECharts option={morosidadZonaOption} style={{ height: chartH, width: '100%' }} opts={{ renderer: 'canvas' }} />
          ) : (
            <p className="text-sm text-muted py-16 text-center">Sin datos por zona</p>
          )}
        </div>

        <div className="card xl:col-span-5">
          <div className="card-title">Estado de pago</div>
          <ReactECharts option={estadoPagoOption} style={{ height: chartH, width: '100%' }} opts={{ renderer: 'canvas' }} />
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
        <div className="card">
          <div className="card-title">
            Morosidad por tipo de contribuyente
            <span className="text-xs font-normal text-mdni-navy/45 dark:text-white/50">RF-17</span>
          </div>
          {porTipo.length > 0 ? (
            <ReactECharts option={tipoMorosidadOption} style={{ height: chartH, width: '100%' }} opts={{ renderer: 'canvas' }} />
          ) : (
            <p className="text-sm text-muted py-16 text-center">Sin datos por tipo</p>
          )}
        </div>

        <div className="card">
          <div className="card-title">
            Tendencia mensual de morosidad
            <span className="text-xs font-normal text-mdni-navy/45 dark:text-white/50">RF-20</span>
          </div>
          {tendencias.length > 0 ? (
            <ReactECharts option={tendenciasOption} style={{ height: chartH, width: '100%' }} opts={{ renderer: 'canvas' }} />
          ) : (
            <p className="text-sm text-muted py-16 text-center">Sin serie temporal disponible</p>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
        <div className="card">
          <div className="card-title">
            Distribución de contribuyentes por zona
            <span className="text-xs font-normal text-mdni-navy/45 dark:text-white/50">Leyenda lateral</span>
          </div>
          {porZona.length > 0 ? (
            <ReactECharts option={zonaDistribucionOption} style={{ height: chartH, width: '100%' }} opts={{ renderer: 'canvas' }} />
          ) : (
            <p className="text-sm text-muted py-16 text-center">Sin datos disponibles</p>
          )}
        </div>

        {canSeePredicciones && (
          <div className="card">
            <div className="card-title">Últimas predicciones de riesgo</div>
            {topPredicciones.length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr>
                      <th className="table-head table-cell text-left">ID</th>
                      <th className="table-head table-cell text-right">Probabilidad</th>
                      <th className="table-head table-cell text-left">Riesgo</th>
                      <th className="table-head table-cell text-left">Modelo</th>
                    </tr>
                  </thead>
                  <tbody>
                    {topPredicciones.map((row) => (
                      <tr key={row.id} className="hover:bg-mdni-surface/60 dark:hover:bg-white/5">
                        <td className="table-cell font-medium">#{row.contribuyente_id}</td>
                        <td className="table-cell text-right">{(row.probabilidad * 100).toFixed(0)}%</td>
                        <td className="table-cell"><RiskBadge level={row.nivel_riesgo} /></td>
                        <td className="table-cell text-xs text-muted">{row.modelo_version || '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="text-sm text-muted py-16 text-center">
                No hay predicciones registradas. Cargue un Excel en «Cargar datos» para generarlas automáticamente.
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
