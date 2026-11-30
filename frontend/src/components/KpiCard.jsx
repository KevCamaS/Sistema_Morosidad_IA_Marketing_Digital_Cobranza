const ACCENT = {
  celeste: 'border-l-mdni-celeste',
  naranja: 'border-l-mdni-naranja',
  verde: 'border-l-mdni-verde',
  camel: 'border-l-mdni-camel',
};

const TREND = {
  up: 'text-mdni-verde dark:text-mdni-verde-light',
  down: 'text-mdni-naranja dark:text-mdni-naranja-light',
  neutral: 'text-mdni-navy/50 dark:text-white/55',
};

export default function KpiCard({ label, value, sub, trend = 'neutral', icon, accent = 'celeste' }) {
  return (
    <div className={`card border-l-4 ${ACCENT[accent] || ACCENT.celeste}`}>
      <div className="flex items-center gap-2 text-xs font-medium text-mdni-navy/60 dark:text-white/70 mb-2">
        <span aria-hidden="true">{icon}</span>
        <span>{label}</span>
      </div>
      <div className="text-2xl sm:text-3xl font-bold text-mdni-navy dark:text-white">{value}</div>
      {sub && <div className={`text-xs mt-1.5 font-medium ${TREND[trend] || TREND.neutral}`}>{sub}</div>}
    </div>
  );
}
