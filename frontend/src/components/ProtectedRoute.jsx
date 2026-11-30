import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { canAccessRoute } from '../config/roles';

function LoadingScreen() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-mdni-surface">
      <div className="page-loading">
        <div className="page-loading-spinner" />
        <span>Cargando sistema…</span>
      </div>
    </div>
  );
}

export function ProtectedRoute() {
  const { isAuthenticated, loading, user } = useAuth();
  const location = useLocation();

  if (loading) return <LoadingScreen />;

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (!canAccessRoute(user.rol, location.pathname)) {
    return <Navigate to="/" replace />;
  }

  return <Outlet />;
}

export function PublicRoute({ children }) {
  const { isAuthenticated, loading } = useAuth();

  if (loading) return <LoadingScreen />;

  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  return children;
}
