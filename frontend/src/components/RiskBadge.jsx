const RISK_STYLES = {
  alto: 'bg-risk-alto-bg text-risk-alto border border-risk-alto/20',
  medio: 'bg-risk-medio-bg text-risk-medio border border-risk-medio/20',
  bajo: 'bg-risk-bajo-bg text-risk-bajo border border-risk-bajo/20',
};

function normalizeLevel(level) {
  const key = (level || 'bajo').toLowerCase();
  if (key === 'alto' || key === 'high') return 'alto';
  if (key === 'medio' || key === 'medium') return 'medio';
  return 'bajo';
}

export default function RiskBadge({ level }) {
  const key = normalizeLevel(level);
  const style = RISK_STYLES[key];
  const label = key.charAt(0).toUpperCase() + key.slice(1);

  return (
    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-md text-xs font-semibold ${style}`}>
      <span className="w-1.5 h-1.5 rounded-full bg-current" aria-hidden="true" />
      {label}
    </span>
  );
}
