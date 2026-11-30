import { useEffect, useState } from 'react';
import { ApiError } from '../api/client';
import api from '../api/client';
import { useAuth } from '../context/AuthContext';
import { ASSIGNABLE_ROLES, getRoleLabel } from '../config/roles';
import Button from '../components/ui/Button';

function formatDate(iso) {
  if (!iso) return '—';
  const normalizedIso =
    typeof iso === 'string' && !/(Z|[+-]\d{2}:\d{2})$/.test(iso)
      ? `${iso}Z`
      : iso;
  return new Date(normalizedIso).toLocaleString('es-PE', {
    dateStyle: 'short',
    timeStyle: 'medium',
    timeZone: 'America/Lima',
  });
}

export default function Administracion() {
  const { user } = useAuth();
  const [tab, setTab] = useState('usuarios');
  const [users, setUsers] = useState([]);
  const [history, setHistory] = useState({ items: [], total: 0, page: 1, pages: 1 });
  const [cargas, setCargas] = useState({ items: [], total: 0, page: 1, pages: 1 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [form, setForm] = useState({
    username: '',
    password: '',
    nombre_completo: '',
    rol: ASSIGNABLE_ROLES[0].id,
  });

  async function loadUsers() {
    const data = await api.get('/api/usuarios');
    setUsers(data);
  }

  async function loadHistory(page = 1) {
    const data = await api.get(`/api/usuarios/historial-accesos?page=${page}&page_size=20`);
    setHistory(data);
  }

  async function loadCargas(page = 1) {
    const data = await api.get(`/api/cargas/historial?page=${page}&page_size=20`);
    setCargas(data);
  }

  useEffect(() => {
    async function init() {
      setLoading(true);
      setError('');
      try {
        await Promise.all([loadUsers(), loadHistory(), loadCargas()]);
      } catch (err) {
        setError(err instanceof ApiError ? err.message : 'No se pudo cargar la administración');
      } finally {
        setLoading(false);
      }
    }
    init();
  }, []);

  async function handleCreate(e) {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      await api.post('/api/usuarios', form);
      setSuccess('Usuario creado correctamente');
      setForm({ username: '', password: '', nombre_completo: '', rol: ASSIGNABLE_ROLES[0].id });
      await loadUsers();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Error al crear usuario');
    }
  }

  async function handleDelete(u) {
    if (u.id === user?.id || u.rol === 'GERENTE_RENTAS') return;
    if (!window.confirm(`¿Eliminar la cuenta @${u.username}? Esta acción no se puede deshacer.`)) return;
    setError('');
    setSuccess('');
    try {
      await api.delete(`/api/usuarios/${u.id}`);
      setSuccess('Usuario eliminado correctamente');
      await loadUsers();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Error al eliminar usuario');
    }
  }

  function eventLabel(row) {
    if (row.evento === 'SALIDA') return 'Salida';
    if (row.evento === 'FALLO' || !row.exito) return 'Intento fallido';
    return 'Entrada';
  }

  async function toggleActive(u) {
    if (u.id === user?.id) return;
    setError('');
    try {
      await api.patch(`/api/usuarios/${u.id}`, { activo: !u.activo });
      await loadUsers();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Error al actualizar usuario');
    }
  }

  if (loading) {
    return (
      <div className="page-loading">
        <div className="page-loading-spinner" />
        <span>Cargando administración…</span>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-6xl">
      <div>
        <h2 className="text-xl font-bold text-mdni-navy dark:text-white">Administración del sistema</h2>
        <p className="text-sm text-mdni-navy/60 dark:text-white/55 mt-1">
          Gestión de cuentas, historial de cargas Excel e historial de accesos.
        </p>
      </div>

      <div className="flex gap-2 border-b border-mdni-celeste/15 dark:border-white/10 pb-1">
        {[
          { id: 'usuarios', label: 'Usuarios' },
          { id: 'cargas', label: 'Historial de cargas' },
          { id: 'historial', label: 'Historial de accesos' },
        ].map(({ id, label }) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={[
              'px-4 py-2 text-sm font-semibold rounded-t-lg transition-colors',
              tab === id
                ? 'text-mdni-celeste border-b-2 border-mdni-celeste bg-mdni-celeste/5'
                : 'text-mdni-navy/50 dark:text-white/50 hover:text-mdni-navy dark:hover:text-white',
            ].join(' ')}
          >
            {label}
          </button>
        ))}
      </div>

      {error && (
        <div role="alert" className="text-sm text-red-700 dark:text-red-300 bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-800/40 rounded-xl px-4 py-3">
          {error}
        </div>
      )}
      {success && (
        <div className="text-sm text-mdni-verde dark:text-mdni-verde-light bg-mdni-verde/10 border border-mdni-verde/20 rounded-xl px-4 py-3">
          {success}
        </div>
      )}

      {tab === 'usuarios' && (
        <div className="grid lg:grid-cols-5 gap-6">
          <div className="lg:col-span-3 card">
            <h3 className="card-title">Usuarios registrados</h3>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-mdni-surface dark:border-white/10">
                    <th className="table-head text-left py-2">Usuario</th>
                    <th className="table-head text-left py-2">Nombre</th>
                    <th className="table-head text-left py-2">Perfil</th>
                    <th className="table-head text-left py-2">Estado</th>
                    <th className="table-head text-right py-2">Acción</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => (
                    <tr key={u.id}>
                      <td className="table-cell font-mono text-xs">@{u.username}</td>
                      <td className="table-cell">{u.nombre_completo}</td>
                      <td className="table-cell">
                        <span className="badge-role">{getRoleLabel(u.rol)}</span>
                      </td>
                      <td className="table-cell">
                        <span className={u.activo ? 'text-mdni-verde font-medium' : 'text-red-500 font-medium'}>
                          {u.activo ? 'Activo' : 'Inactivo'}
                        </span>
                      </td>
                      <td className="table-cell text-right space-x-1">
                        {u.rol !== 'GERENTE_RENTAS' && u.id !== user?.id && (
                          <>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => toggleActive(u)}
                            >
                              {u.activo ? 'Desactivar' : 'Activar'}
                            </Button>
                            <Button
                              variant="ghost"
                              size="sm"
                              className="!text-red-600"
                              onClick={() => handleDelete(u)}
                            >
                              Eliminar
                            </Button>
                          </>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="lg:col-span-2 card">
            <h3 className="card-title">Crear usuario</h3>
            <form onSubmit={handleCreate} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold mb-1">Nombre completo</label>
                <input
                  className="input-field"
                  required
                  value={form.nombre_completo}
                  onChange={(e) => setForm({ ...form, nombre_completo: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1">Usuario</label>
                <input
                  className="input-field"
                  required
                  placeholder="nombre.apellido"
                  value={form.username}
                  onChange={(e) => setForm({ ...form, username: e.target.value.toLowerCase() })}
                />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1">Contraseña</label>
                <input
                  type="password"
                  className="input-field"
                  required
                  minLength={8}
                  value={form.password}
                  onChange={(e) => setForm({ ...form, password: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1">Perfil de acceso</label>
                <select
                  className="input-field"
                  value={form.rol}
                  onChange={(e) => setForm({ ...form, rol: e.target.value })}
                >
                  {ASSIGNABLE_ROLES.map((r) => (
                    <option key={r.id} value={r.id}>{r.label}</option>
                  ))}
                </select>
              </div>
              <Button type="submit" variant="primary" className="w-full">
                Registrar usuario
              </Button>
            </form>
          </div>
        </div>
      )}

      {tab === 'cargas' && (
        <div className="card">
          <h3 className="card-title">
            Historial de cargas Excel
            <span className="text-xs font-normal text-mdni-navy/50">{cargas.total} registros</span>
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-mdni-surface dark:border-white/10">
                  <th className="table-head text-left py-2">Fecha</th>
                  <th className="table-head text-left py-2">Archivo</th>
                  <th className="table-head text-left py-2">Usuario</th>
                  <th className="table-head text-right py-2">Contrib.</th>
                  <th className="table-head text-right py-2">Deuda</th>
                  <th className="table-head text-left py-2">Estado</th>
                  <th className="table-head text-left py-2">Detalle</th>
                </tr>
              </thead>
              <tbody>
                {cargas.items.map((row) => (
                  <tr key={row.id}>
                    <td className="table-cell text-xs whitespace-nowrap">{formatDate(row.fecha_carga)}</td>
                    <td className="table-cell text-xs max-w-[12rem] truncate" title={row.nombre_archivo}>{row.nombre_archivo}</td>
                    <td className="table-cell font-mono text-xs">@{row.usuario}</td>
                    <td className="table-cell text-right tabular-nums">{row.filas_contrib}</td>
                    <td className="table-cell text-right tabular-nums">{row.filas_deuda}</td>
                    <td className="table-cell">
                      <span className={
                        row.estado === 'COMPLETADO'
                          ? 'text-mdni-verde font-medium text-xs'
                          : row.estado === 'FALLIDO'
                            ? 'text-red-600 font-medium text-xs'
                            : 'text-mdni-camel font-medium text-xs'
                      }>
                        {row.estado}
                      </span>
                    </td>
                    <td className="table-cell text-xs text-muted max-w-[14rem] truncate" title={row.mensaje}>{row.mensaje || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {cargas.items.length === 0 && (
            <p className="text-sm text-muted text-center py-8">Aún no hay cargas registradas desde el sistema web.</p>
          )}
          {cargas.pages > 1 && (
            <div className="flex justify-center gap-2 mt-4">
              <Button variant="outline" size="sm" disabled={cargas.page <= 1} onClick={() => loadCargas(cargas.page - 1)}>
                Anterior
              </Button>
              <span className="text-sm self-center text-mdni-navy/60">Página {cargas.page} de {cargas.pages}</span>
              <Button variant="outline" size="sm" disabled={cargas.page >= cargas.pages} onClick={() => loadCargas(cargas.page + 1)}>
                Siguiente
              </Button>
            </div>
          )}
        </div>
      )}

      {tab === 'historial' && (
        <div className="card">
          <h3 className="card-title">
            Historial de accesos
            <span className="text-xs font-normal text-mdni-navy/50">{history.total} registros</span>
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-mdni-surface dark:border-white/10">
                  <th className="table-head text-left py-2">Fecha</th>
                  <th className="table-head text-left py-2">Usuario</th>
                  <th className="table-head text-left py-2">Nombre</th>
                  <th className="table-head text-left py-2">Evento</th>
                  <th className="table-head text-left py-2">IP</th>
                </tr>
              </thead>
              <tbody>
                {history.items.map((row) => (
                  <tr key={row.id}>
                    <td className="table-cell text-xs whitespace-nowrap">{formatDate(row.fecha_acceso)}</td>
                    <td className="table-cell font-mono text-xs">@{row.username}</td>
                    <td className="table-cell">{row.nombre_completo || '—'}</td>
                    <td className="table-cell text-xs font-medium">{eventLabel(row)}</td>
                    <td className="table-cell text-xs font-mono">{row.ip_address || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {history.pages > 1 && (
            <div className="flex justify-center gap-2 mt-4">
              <Button
                variant="outline"
                size="sm"
                disabled={history.page <= 1}
                onClick={() => loadHistory(history.page - 1)}
              >
                Anterior
              </Button>
              <span className="text-sm self-center text-mdni-navy/60">
                Página {history.page} de {history.pages}
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={history.page >= history.pages}
                onClick={() => loadHistory(history.page + 1)}
              >
                Siguiente
              </Button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
