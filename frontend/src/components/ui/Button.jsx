const VARIANTS = {
  primary:
    'bg-mdni-naranja text-white hover:bg-mdni-naranja-light focus-visible:ring-mdni-naranja shadow-sm',
  secondary:
    'bg-mdni-celeste text-white hover:bg-mdni-celeste-light focus-visible:ring-mdni-celeste shadow-sm',
  outline:
    'bg-transparent text-mdni-camel border-2 border-mdni-camel hover:bg-mdni-camel/10 focus-visible:ring-mdni-camel',
  ghost:
    'bg-transparent text-mdni-navy/70 hover:bg-mdni-surface hover:text-mdni-navy focus-visible:ring-mdni-celeste',
  danger:
    'bg-red-600 text-white hover:bg-red-700 focus-visible:ring-red-500 shadow-sm',
};

const SIZES = {
  sm: 'px-3 py-1.5 text-xs',
  md: 'px-4 py-2 text-sm',
  lg: 'px-5 py-2.5 text-base',
};

export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  type = 'button',
  className = '',
  disabled = false,
  loading = false,
  icon,
  ...props
}) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      className={[
        'inline-flex items-center justify-center gap-2 font-semibold rounded-lg transition-colors',
        'disabled:opacity-50 disabled:cursor-not-allowed',
        VARIANTS[variant] || VARIANTS.primary,
        SIZES[size] || SIZES.md,
        className,
      ].join(' ')}
      {...props}
    >
      {loading ? (
        <span
          className="w-4 h-4 border-2 border-current/30 border-t-current rounded-full animate-spin"
          aria-hidden="true"
        />
      ) : (
        icon && <span aria-hidden="true">{icon}</span>
      )}
      {children}
    </button>
  );
}
