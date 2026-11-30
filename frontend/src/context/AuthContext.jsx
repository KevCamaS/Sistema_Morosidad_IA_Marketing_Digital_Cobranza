import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import api, { ApiError } from '../api/client';

const TOKEN_KEY = 'mdni_token';
const USER_KEY = 'mdni_user';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const stored = localStorage.getItem(USER_KEY);
      return stored ? JSON.parse(stored) : null;
    } catch {
      return null;
    }
  });
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY));
  const [loading, setLoading] = useState(!!localStorage.getItem(TOKEN_KEY));

  const persistSession = useCallback((accessToken, usuario) => {
    localStorage.setItem(TOKEN_KEY, accessToken);
    localStorage.setItem(USER_KEY, JSON.stringify(usuario));
    setToken(accessToken);
    setUser(usuario);
    setLoading(false);
  }, []);

  const clearSession = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    setToken(null);
    setUser(null);
    setLoading(false);
  }, []);

  const logout = useCallback(async () => {
    try {
      await api.post('/api/auth/logout', {});
    } catch {
      /* registrar salida es best-effort */
    }
    clearSession();
  }, [clearSession]);

  const login = useCallback(
    async (username, password) => {
      const data = await api.post('/api/auth/login', { username, password });
      persistSession(data.access_token, data.usuario);
      return data.usuario;
    },
    [persistSession],
  );

  useEffect(() => {
    if (!token) {
      setLoading(false);
      return;
    }

    if (user) {
      setLoading(false);
      return;
    }

    let cancelled = false;

    async function validateSession() {
      setLoading(true);
      try {
        const me = await api.get('/api/auth/me');
        if (!cancelled) {
          setUser(me);
          localStorage.setItem(USER_KEY, JSON.stringify(me));
        }
      } catch (err) {
        if (!cancelled && err instanceof ApiError && err.status === 401) {
          clearSession();
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    validateSession();
    return () => {
      cancelled = true;
    };
  }, [token, clearSession]);

  const value = useMemo(
    () => ({
      user,
      token,
      loading,
      isAuthenticated: !!token && !!user,
      login,
      logout,
    }),
    [user, token, loading, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth debe usarse dentro de AuthProvider');
  }
  return ctx;
}

export { TOKEN_KEY };
