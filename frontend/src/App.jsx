import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import { ProtectedRoute, PublicRoute } from './components/ProtectedRoute';
import Dashboard from './pages/Dashboard';
import Predicciones from './pages/Predicciones';
import ImportExcel from './pages/ImportExcel';
import Contribuyentes from './pages/Contribuyentes';
import Login from './pages/Login';
import Administracion from './pages/Administracion';
import Campanas from './pages/Campanas';

export default function App() {
  return (
    <Routes>
      <Route
        path="/login"
        element={
          <PublicRoute>
            <Login />
          </PublicRoute>
        }
      />

      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="predicciones" element={<Predicciones />} />
          <Route path="campanas" element={<Campanas />} />
          <Route path="cargar-datos" element={<ImportExcel />} />
          <Route path="contribuyentes" element={<Contribuyentes />} />
          <Route path="administracion" element={<Administracion />} />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
