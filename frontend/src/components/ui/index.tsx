import React from 'react';
import { Loader2 } from 'lucide-react';
import { cn } from '../../utils/formatters';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'copper' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
  icon?: React.ReactNode;
}

export const Button: React.FC<ButtonProps> = ({
  variant = 'primary',
  size = 'md',
  loading = false,
  icon,
  children,
  className,
  disabled,
  ...props
}) => {
  const variants = {
    primary: 'bg-forest-800 text-ivory-50 hover:bg-forest-700 border border-forest-800 shadow-subtle',
    secondary: 'bg-ivory-200 text-forest-900 hover:bg-ivory-300 border border-paper-300',
    outline: 'bg-transparent text-forest-900 hover:bg-sage-100 border border-sage-400/70',
    copper: 'bg-copper-500 text-ivory-50 hover:bg-copper-600 border border-copper-500 shadow-subtle',
    ghost: 'bg-transparent text-charcoal-800 hover:bg-sage-100/80 border border-transparent',
    danger: 'bg-red-900 text-ivory-50 hover:bg-red-800 border border-red-900',
  };
  const sizes = {
    sm: 'px-3 py-1.5 text-xs gap-1.5 rounded-sm',
    md: 'px-4 py-2.5 text-sm gap-2 rounded-sm',
    lg: 'px-6 py-3.5 text-sm gap-2.5 rounded-sm tracking-wide',
  };
  return (
    <button
      disabled={disabled || loading}
      className={cn(
        'inline-flex items-center justify-center font-medium transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-limepulse-400/60 focus:ring-offset-1 disabled:opacity-55 disabled:cursor-not-allowed active:scale-[0.99]',
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    >
      {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : icon}
      {children}
    </button>
  );
};

export const Badge: React.FC<{
  children: React.ReactNode;
  variant?: 'forest' | 'lime' | 'copper' | 'sage' | 'ivory' | 'danger';
  className?: string;
}> = ({ children, variant = 'sage', className }) => {
  const styles = {
    forest: 'bg-forest-800 text-ivory-50 border-forest-700',
    lime: 'bg-limepulse-400/20 text-forest-900 border-limepulse-500/40',
    copper: 'bg-copper-500/15 text-copper-600 border-copper-500/35',
    sage: 'bg-sage-100 text-forest-800 border-sage-200',
    ivory: 'bg-ivory-200 text-charcoal-800 border-paper-300',
    danger: 'bg-red-900/10 text-red-900 border-red-900/25',
  };
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1 px-2 py-0.5 rounded-sm border font-mono text-[10px] font-medium uppercase tracking-wider',
        styles[variant],
        className
      )}
    >
      {children}
    </span>
  );
};

export const SectionCard: React.FC<{
  children: React.ReactNode;
  className?: string;
  padded?: boolean;
}> = ({ children, className, padded = true }) => (
  <div
    className={cn(
      'bg-ivory-50 border border-paper-200 rounded-sm shadow-subtle',
      padded && 'p-5 sm:p-6',
      className
    )}
  >
    {children}
  </div>
);

export const MetricTile: React.FC<{
  label: string;
  value: string;
  sublabel?: string;
  accent?: 'forest' | 'copper' | 'lime' | 'neutral';
  icon?: React.ReactNode;
}> = ({ label, value, sublabel, accent = 'neutral', icon }) => {
  const topBorder = {
    forest: 'border-t-2 border-t-forest-800',
    copper: 'border-t-2 border-t-copper-500',
    lime: 'border-t-2 border-t-limepulse-500',
    neutral: 'border-t-2 border-t-sage-400',
  };
  return (
    <div className={cn('bg-ivory-50 border border-paper-200 p-5 rounded-sm', topBorder[accent])}>
      <div className="flex items-start justify-between gap-2">
        <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-sage-600">{label}</p>
        {icon && <span className="text-forest-700">{icon}</span>}
      </div>
      <p className="font-display text-2xl sm:text-3xl font-semibold text-forest-900 mt-2 tracking-tight">
        {value}
      </p>
      {sublabel && <p className="text-xs text-sage-600 mt-1.5">{sublabel}</p>}
    </div>
  );
};

export const EmptyState: React.FC<{
  icon: React.ReactNode;
  title: string;
  description: string;
  action?: React.ReactNode;
}> = ({ icon, title, description, action }) => (
  <div className="flex flex-col items-center justify-center text-center py-14 px-6 border border-dashed border-paper-300 bg-ivory-50/60 rounded-sm">
    <div className="h-12 w-12 rounded-sm bg-sage-100 border border-sage-200 flex items-center justify-center text-forest-700 mb-4">
      {icon}
    </div>
    <h3 className="font-display text-lg font-semibold text-forest-900">{title}</h3>
    <p className="text-sm text-sage-600 mt-1.5 max-w-md">{description}</p>
    {action && <div className="mt-5">{action}</div>}
  </div>
);

export const PageHeader: React.FC<{
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: React.ReactNode;
}> = ({ eyebrow, title, description, actions }) => (
  <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-5 mb-6 border-b border-paper-200">
    <div>
      {eyebrow && (
        <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-copper-500 mb-1.5">
          {eyebrow}
        </p>
      )}
      <h1 className="font-display text-2xl sm:text-3xl font-semibold text-forest-900 tracking-tight">
        {title}
      </h1>
      {description && <p className="text-sm text-sage-600 mt-1.5 max-w-2xl">{description}</p>}
    </div>
    {actions && <div className="flex flex-wrap items-center gap-2.5 shrink-0">{actions}</div>}
  </div>
);
