import { useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { getRoleLabel, PAGE_TITLES } from '../config/roles';
import Sidebar from './Sidebar';

function UserInitials({ name }) {
  if (!name) return 'MD';
  const parts = name.trim().split(/\s+/);
  if (parts.length >= 2) {
    return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
  }
  return name.slice(0, 2).toUpperCase();
}

export default function Layout() {
  const { pathname } = useLocation();
  const { user } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);

  const title = PAGE_TITLES[pathname] || 'Sistema MDNI';

  return (
    <div className="flex h-screen min-h-[600px] bg-mdni-surface dark:bg-mdni-navy-dark">
      <Sidebar mobileOpen={mobileOpen} onMobileClose={() => setMobileOpen(false)} />

      <div className="flex-1 flex flex-col overflow-hidden min-w-0">
        <header className="bg-white dark:bg-mdni-navy-light border-b border-mdni-celeste/15 dark:border-white/10 px-4 sm:px-6 py-3 flex items-center justify-between shrink-0 shadow-sm">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              className="lg:hidden p-2 -ml-2 rounded-lg text-mdni-navy dark:text-white hover:bg-mdni-surface dark:hover:bg-white/10"
              aria-label="Abrir menú de navegación"
              onClick={() => setMobileOpen(true)}
            >
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
            <div className="min-w-0">
              <h1 className="text-base sm:text-lg font-bold text-mdni-navy dark:text-white truncate">{title}</h1>
              <p className="text-xs text-mdni-navy/50 dark:text-white/45 hidden sm:block">
                Municipalidad Distrital de Nuevo Imperial
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 sm:gap-3 shrink-0">
            <span className="hidden md:inline text-xs font-medium text-mdni-celeste bg-mdni-celeste/10 dark:bg-mdni-celeste/20 px-2.5 py-1 rounded-full border border-mdni-celeste/20">
              Período 2026
            </span>

            {user && (
              <span className="badge-role hidden md:inline-flex">
                {getRoleLabel(user.rol)}
              </span>
            )}

            {user && (
              <div
                className="flex items-center gap-2 pl-2 sm:pl-3 border-l border-mdni-surface dark:border-white/10"
                title={user.nombre_completo}
              >
                <span className="hidden sm:block text-xs text-mdni-navy/70 dark:text-white/70 max-w-[8rem] truncate">
                  {user.nombre_completo}
                </span>
                <div
                  className="w-8 h-8 rounded-full bg-mdni-celeste/15 text-mdni-celeste text-xs font-bold
                    flex items-center justify-center"
                  aria-hidden="true"
                >
                  <UserInitials name={user.nombre_completo} />
                </div>
              </div>
            )}
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-4 sm:p-6 scrollbar-thin">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
