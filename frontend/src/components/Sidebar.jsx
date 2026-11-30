import { useState } from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { getNavItemsForRole, getRoleLabel } from '../config/roles';
import api, { ApiError } from '../api/client';
import ExcelFormatModal from './ExcelFormatModal';
import GuideModal from './GuideModal';
import Button from './ui/Button';

function UserInitials({ name }) {
  if (!name) return 'MD';
  const parts = name.trim().split(/\s+/);
  if (parts.length >= 2) {
    return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
  }
  return name.slice(0, 2).toUpperCase();
}

export default function Sidebar({ mobileOpen, onMobileClose }) {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [guideOpen, setGuideOpen] = useState(false);
  const [excelFormatOpen, setExcelFormatOpen] = useState(false);
  const navItems = getNavItemsForRole(user?.rol);

  async function handleDownloadGuide() {
    try {
      await api.download('/api/guias/usuario.pdf', `Guia_${user?.rol || 'MDNI'}.pdf`);
    } catch (err) {
      const message = err instanceof ApiError ? err.message : 'No se pudo descargar la guía.';
      window.alert(message);
    }
  }

  const sidebarContent = (
    <>
      <div className="px-4 py-5 border-b border-white/10">
        <div className="flex items-center gap-3">
          <img
            src="/logo-mdni.png"
            alt="Escudo MDNI"
            className="w-11 h-11 object-contain shrink-0 drop-shadow-md"
          />
          <div className="min-w-0">
            <p className="text-sm font-bold text-white leading-tight truncate">
              Sistema de Rentas
            </p>
            <p className="text-[11px] text-mdni-celeste-light/80 truncate">
              Nuevo Imperial
            </p>
          </div>
        </div>
      </div>

      <nav className="flex-1 p-3 overflow-y-auto scrollbar-thin" aria-label="Navegación principal">
        {navItems.map(({ to, label, icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            onClick={onMobileClose}
            className={({ isActive }) =>
              [
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm mb-1 transition-all',
                isActive
                  ? 'bg-mdni-celeste text-white font-semibold shadow-sm'
                  : 'text-white/70 hover:bg-white/10 hover:text-white',
              ].join(' ')
            }
          >
            <span className="text-base w-5 text-center" aria-hidden="true">
              {icon}
            </span>
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="p-3 border-t border-white/10 space-y-2">
        <Button
          variant="outline"
          size="sm"
          className="w-full !text-white !border-white/30 hover:!bg-white/10"
          icon={theme === 'dark' ? '☀️' : '🌙'}
          onClick={toggleTheme}
        >
          Modo {theme === 'dark' ? 'claro' : 'oscuro'}
        </Button>

        <Button
          variant="outline"
          size="sm"
          className="w-full !text-white !border-white/30 hover:!bg-white/10"
          icon="📖"
          onClick={() => setGuideOpen(true)}
        >
          Guía de uso
        </Button>

        <Button
          variant="outline"
          size="sm"
          className="w-full !text-white !border-white/30 hover:!bg-white/10"
          icon="⬇️"
          onClick={handleDownloadGuide}
        >
          Descargar guía PDF
        </Button>

        <Button
          variant="outline"
          size="sm"
          className="w-full !text-white !border-white/30 hover:!bg-white/10"
          icon="🧩"
          onClick={() => setExcelFormatOpen(true)}
        >
          Formato de Excel
        </Button>

        {user && (
          <div className="px-3 py-3 rounded-lg bg-white/5">
            <div className="flex items-center gap-3">
              <div
                className="w-9 h-9 rounded-full bg-mdni-celeste/20 text-mdni-celeste-light
                  text-xs font-bold flex items-center justify-center shrink-0"
                aria-hidden="true"
              >
                <UserInitials name={user.nombre_completo} />
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium text-white truncate">
                  {user.nombre_completo}
                </p>
                <p className="text-[11px] text-white/50 truncate">@{user.username}</p>
              </div>
            </div>
            <span className="badge-role mt-2 inline-block !text-[10px] !py-0.5">
              {getRoleLabel(user.rol)}
            </span>
          </div>
        )}

        <Button
          variant="ghost"
          size="sm"
          className="w-full !text-white/70 hover:!bg-white/10 hover:!text-white"
          onClick={logout}
        >
          Cerrar sesión
        </Button>

        <p className="text-[10px] text-white/30 text-center pt-1">MDNI v2.0 · RSU 2026</p>
      </div>

      <GuideModal open={guideOpen} onClose={() => setGuideOpen(false)} />
      <ExcelFormatModal open={excelFormatOpen} onClose={() => setExcelFormatOpen(false)} />
    </>
  );

  return (
    <>
      <aside
        className="hidden lg:flex w-60 min-w-[15rem] bg-mdni-navy flex-col h-full shadow-sidebar shrink-0"
        aria-label="Barra lateral"
      >
        {sidebarContent}
      </aside>

      {mobileOpen && (
        <div className="lg:hidden fixed inset-0 z-40 flex" role="presentation">
          <button
            type="button"
            className="absolute inset-0 bg-mdni-navy/60 backdrop-blur-sm"
            aria-label="Cerrar menú"
            onClick={onMobileClose}
          />
          <aside
            className="relative w-72 max-w-[85vw] bg-mdni-navy flex flex-col h-full shadow-sidebar animate-in"
            aria-label="Menú de navegación"
          >
            <div className="flex justify-end p-3 lg:hidden">
              <button
                type="button"
                onClick={onMobileClose}
                className="text-white/70 hover:text-white p-1 text-xl"
                aria-label="Cerrar menú"
              >
                ×
              </button>
            </div>
            <div className="flex flex-col flex-1 -mt-2 overflow-hidden">
              {sidebarContent}
            </div>
          </aside>
        </div>
      )}
    </>
  );
}
