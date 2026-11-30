import { useEffect, useMemo, useState } from 'react';
import RiskBadge from '../components/RiskBadge';
import api from '../api/client';

function mapContribuyente(row) {
  const tieneDeuda = row.tiene_deuda;
  let estado = 'Al día';
  if (typeof tieneDeuda === 'string') {
    const v = tieneDeuda.toUpperCase();
    estado = v === 'SI' || v === 'SÍ' ? 'Moroso' : 'Al día';
  } else if (tieneDeuda === true) {
    estado = 'Moroso';
  }

  return {
    id: row.id,
    nombre: row.nombre_contribuyente || row.nombre || '—',
    dni: row.dni_ruc || row.dni || '—',
    zona: row.zona || 'Sin zona',
    tributo: row.tipo_predio || row.tipo_contribuyente || '—',
    estado: row.estado || estado,
    deuda: row.deuda ?? (estado === 'Moroso' ? 1 : 0),
    riesgo: row.riesgo || (estado === 'Moroso' ? 'medio' : 'bajo'),
    valorAutoavaluo: row.valor_autoavaluo,
  };
}

export default function Contribuyentes() {
  const [contribuyentes, setContribuyentes] = useState([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadContribuyentes() {
      try {
        const data = await api.get('/api/contribuyentes?page_size=500');
        const items = (data.items || []).map(mapContribuyente);
        setContribuyentes(items);
        setTotal(data.total ?? items.length);
      } catch {
        setContribuyentes([]);
        setTotal(0);
      } finally {
        setLoading(false);
      }
    }
    loadContribuyentes();
  }, []);

  const filtrados = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return contribuyentes;
    return contribuyentes.filter(
      (c) =>
        c.nombre.toLowerCase().includes(q) ||
        c.dni.includes(q) ||
        c.zona.toLowerCase().includes(q) ||
        c.tributo.toLowerCase().includes(q) ||
        c.estado.toLowerCase().includes(q),
    );
  }, [contribuyentes, search]);

  const formatCurrency = (n) => {
    if (!n || n === 0) return '—';
    if (n === 1) return 'Con deuda';
    return `S/ ${Number(n).toLocaleString('es-PE', { maximumFractionDigits: 0 })}`;
  };

  const estadoClass = (estado) => {
    if (estado === 'Al día') return 'text-mdni-verde bg-mdni-verde/10 border border-mdni-verde/20';
    if (estado === 'Moroso') return 'text-mdni-naranja bg-mdni-naranja/10 border border-mdni-naranja/20';
    return 'text-mdni-camel bg-mdni-camel/10 border border-mdni-camel/20';
  };

  if (loading) {
    return (
      <div className="page-loading">
        <div className="page-loading-spinner" />
        <span>Cargando contribuyentes…</span>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="card">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-4">
          <div>
            <div className="card-title mb-0">
              Listado de contribuyentes
              <span className="text-mdni-celeste ml-2" aria-hidden="true">👥</span>
            </div>
            <p className="text-xs text-mdni-navy/50 mt-1">
              {filtrados.length} de {total} registros
            </p>
          </div>
          <div className="relative w-full sm:w-80">
            <label htmlFor="buscar-contribuyente" className="sr-only">
              Buscar contribuyente
            </label>
            <span
              className="absolute left-3 top-1/2 -translate-y-1/2 text-mdni-navy/40 text-sm"
              aria-hidden="true"
            >
              🔍
            </span>
            <input
              id="buscar-contribuyente"
              type="search"
              placeholder="Buscar por nombre, DNI/RUC, zona…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="input-field pl-9"
            />
          </div>
        </div>

        <div className="overflow-x-auto scrollbar-thin">
          <table className="w-full min-w-[640px]">
            <thead>
              <tr>
                <th className="table-head table-cell text-left">Nombre</th>
                <th className="table-head table-cell text-left">DNI/RUC</th>
                <th className="table-head table-cell text-left">Zona</th>
                <th className="table-head table-cell text-left">Tipo predio</th>
                <th className="table-head table-cell text-left">Estado</th>
                <th className="table-head table-cell text-right">Autoavalúo</th>
                <th className="table-head table-cell text-left">Riesgo</th>
              </tr>
            </thead>
            <tbody>
              {filtrados.map((row) => (
                <tr key={row.id} className="hover:bg-mdni-surface/60">
                  <td className="table-cell font-medium">{row.nombre}</td>
                  <td className="table-cell text-mdni-navy/50">{row.dni}</td>
                  <td className="table-cell">{row.zona}</td>
                  <td className="table-cell">{row.tributo}</td>
                  <td className="table-cell">
                    <span className={`text-xs font-semibold px-2 py-0.5 rounded-md ${estadoClass(row.estado)}`}>
                      {row.estado}
                    </span>
                  </td>
                  <td className="table-cell text-right">
                    {row.valorAutoavaluo
                      ? `S/ ${Number(row.valorAutoavaluo).toLocaleString('es-PE')}`
                      : '—'}
                  </td>
                  <td className="table-cell">
                    <RiskBadge level={row.riesgo} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {filtrados.length === 0 && (
          <p className="text-sm text-mdni-navy/50 text-center py-8">
            {search
              ? `No se encontraron contribuyentes para "${search}".`
              : 'No hay contribuyentes registrados.'}
          </p>
        )}
      </div>
    </div>
  );
}
