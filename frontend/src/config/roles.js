export const ROLES = {
  GERENTE_RENTAS: 'GERENTE_RENTAS',
  FISCALIZACION: 'FISCALIZACION',
  RECAUDACION: 'RECAUDACION',
  COACTIVO: 'COACTIVO',
};

export const ROLE_LABELS = {
  [ROLES.GERENTE_RENTAS]: 'Gerente de Rentas',
  [ROLES.FISCALIZACION]: 'Fiscalización',
  [ROLES.RECAUDACION]: 'Recaudación',
  [ROLES.COACTIVO]: 'Coactivo',
};

export const ROLE_WELCOME = {
  [ROLES.GERENTE_RENTAS]: 'Visión integral de recaudación, predicciones y administración del sistema.',
  [ROLES.FISCALIZACION]: 'Enfoque en predicciones de morosidad y seguimiento de contribuyentes.',
  [ROLES.RECAUDACION]: 'Indicadores de recaudación y consulta del padrón tributario.',
  [ROLES.COACTIVO]: 'Priorización de casos de alto riesgo para gestión coactiva.',
};

export const NAV_ITEMS = [
  {
    id: 'dashboard',
    to: '/',
    label: 'Dashboard',
    icon: '📊',
    description: 'Panel de indicadores y KPIs',
  },
  {
    id: 'predicciones',
    to: '/predicciones',
    label: 'Predicciones',
    icon: '⚠️',
    description: 'Modelo ML de morosidad',
  },
  {
    id: 'campanas',
    to: '/campanas',
    label: 'Campañas IA',
    icon: '📣',
    description: 'Segmentar, personalizar y medir cobranza',
  },
  {
    id: 'cargar-datos',
    to: '/cargar-datos',
    label: 'Cargar datos',
    icon: '📤',
    description: 'Importación Excel ETL',
  },
  {
    id: 'contribuyentes',
    to: '/contribuyentes',
    label: 'Contribuyentes',
    icon: '👥',
    description: 'Registro tributario',
  },
  {
    id: 'administracion',
    to: '/administracion',
    label: 'Administración',
    icon: '🛡️',
    description: 'Usuarios e historial de accesos',
  },
];

/** Módulos visibles por rol — vistas independientes según perfil */
export const ROLE_PERMISSIONS = {
  [ROLES.GERENTE_RENTAS]: ['dashboard', 'predicciones', 'campanas', 'cargar-datos', 'contribuyentes', 'administracion'],
  [ROLES.FISCALIZACION]: ['dashboard', 'predicciones', 'campanas', 'contribuyentes'],
  [ROLES.RECAUDACION]: ['dashboard', 'campanas', 'contribuyentes'],
  [ROLES.COACTIVO]: ['dashboard', 'predicciones'],
};

export const ASSIGNABLE_ROLES = [
  { id: ROLES.FISCALIZACION, label: ROLE_LABELS[ROLES.FISCALIZACION] },
  { id: ROLES.RECAUDACION, label: ROLE_LABELS[ROLES.RECAUDACION] },
  { id: ROLES.COACTIVO, label: ROLE_LABELS[ROLES.COACTIVO] },
];

export const PAGE_TITLES = {
  '/': 'Panel principal de recaudación',
  '/predicciones': 'Predicciones de morosidad',
  '/campanas': 'Campañas IA de cobranza',
  '/cargar-datos': 'Carga de datos Excel',
  '/contribuyentes': 'Registro de contribuyentes',
  '/administracion': 'Administración del sistema',
};

export function getRoleLabel(role) {
  return ROLE_LABELS[role] || role || 'Usuario';
}

export function getRoleWelcome(role) {
  return ROLE_WELCOME[role] || 'Bienvenido al sistema de gestión tributaria MDNI.';
}

export function getNavItemsForRole(role) {
  const allowed = ROLE_PERMISSIONS[role] || ROLE_PERMISSIONS[ROLES.RECAUDACION];
  return NAV_ITEMS.filter((item) => allowed.includes(item.id));
}

export function canAccessRoute(role, pathname) {
  const routeId =
    pathname === '/'
      ? 'dashboard'
      : pathname.replace(/^\//, '').split('/')[0];
  const allowed = ROLE_PERMISSIONS[role] || [];
  return allowed.includes(routeId);
}
