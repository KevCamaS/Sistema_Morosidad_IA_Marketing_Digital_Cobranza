import { useState } from 'react';
import { Navigate, useLocation, useNavigate } from 'react-router-dom';
import { ApiError } from '../api/client';
import { useAuth } from '../context/AuthContext';
import Button from '../components/ui/Button';

export default function Login() {
  const { login, isAuthenticated, loading: authLoading } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const from = location.state?.from?.pathname || '/';

  if (authLoading) {
    return (
      <div className="min-h-screen login-bg relative">
        <div className="login-bg-overlay" aria-hidden="true" />
        <div className="relative z-10 min-h-screen flex items-center justify-center">
          <div className="page-loading !text-white/80">
            <div className="page-loading-spinner" />
            <span>Verificando sesión…</span>
          </div>
        </div>
      </div>
    );
  }

  if (isAuthenticated) {
    return <Navigate to={from} replace />;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(username.trim(), password);
      navigate(from, { replace: true });
    } catch (err) {
      if (err instanceof ApiError) {
        setError(typeof err.data === 'string' ? err.data : err.message);
      } else {
        setError('No se pudo conectar con el servidor. Verifique que el backend esté activo.');
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen login-bg relative overflow-hidden">
      <div className="login-bg-overlay" aria-hidden="true" />

      <div className="relative z-10 min-h-screen flex flex-col lg:flex-row">
        <section
          className="lg:w-[52%] flex flex-col justify-center p-8 sm:p-12 lg:p-14 text-white"
          aria-label="Identidad institucional"
        >
          <div className="flex items-center gap-4 mb-8">
            <div className="login-logo-ring">
              <img
                src="/logo-mdni.png"
                alt="Escudo Municipalidad de Nuevo Imperial"
                className="w-24 h-24 sm:w-32 sm:h-32 object-contain drop-shadow-2xl"
              />
            </div>
            <div>
              <p className="text-mdni-celeste-light text-xs sm:text-sm font-semibold tracking-widest uppercase drop-shadow">
                Distrito de Nuevo Imperial · Cañete
              </p>
              <h1 className="text-2xl sm:text-3xl font-bold leading-tight mt-1 drop-shadow-md">
                Municipalidad Distrital
                <br />
                de Nuevo Imperial
              </h1>
            </div>
          </div>

          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-extrabold leading-tight tracking-tight max-w-lg drop-shadow-lg">
            Área de Rentas
          </h2>

          <p className="text-xs text-white/40 mt-10">© 2026 MDNI</p>
        </section>

        <section className="flex-1 flex items-center justify-center p-6 sm:p-10 lg:p-14">
          <div className="w-full max-w-[420px]">
            <div className="login-card">
              <div className="lg:hidden flex justify-center mb-6">
                <img
                  src="/logo-mdni.png"
                  alt=""
                  className="w-16 h-16 object-contain"
                  aria-hidden="true"
                />
              </div>

              <div className="mb-8 text-center lg:text-left">
                <h3 className="text-2xl font-bold text-mdni-navy dark:text-white">
                  Iniciar sesión
                </h3>
                <p className="text-sm text-mdni-navy/60 dark:text-white/55 mt-2">
                  Ingrese sus credenciales institucionales
                </p>
              </div>

              <form onSubmit={handleSubmit} className="space-y-5" noValidate>
                <div>
                  <label
                    htmlFor="username"
                    className="block text-sm font-semibold text-mdni-navy dark:text-white/90 mb-2"
                  >
                    Usuario
                  </label>
                  <input
                    id="username"
                    name="username"
                    type="text"
                    autoComplete="username"
                    required
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    className="input-field login-input"
                    placeholder="nombre.apellido"
                  />
                </div>

                <div>
                  <label
                    htmlFor="password"
                    className="block text-sm font-semibold text-mdni-navy dark:text-white/90 mb-2"
                  >
                    Contraseña
                  </label>
                  <input
                    id="password"
                    name="password"
                    type="password"
                    autoComplete="current-password"
                    required
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="input-field login-input"
                    placeholder="••••••••"
                  />
                </div>

                {error && (
                  <div
                    role="alert"
                    className="text-sm text-red-700 dark:text-red-300 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-800/50 rounded-xl px-4 py-3"
                  >
                    {error}
                  </div>
                )}

                <Button type="submit" variant="primary" className="w-full !py-3 !text-base" loading={loading}>
                  Ingresar
                </Button>
              </form>

              <p className="text-xs text-mdni-navy/45 dark:text-white/40 text-center mt-6">
                Acceso exclusivo para personal autorizado.
              </p>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
