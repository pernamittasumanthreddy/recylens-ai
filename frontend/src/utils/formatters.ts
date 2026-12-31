export function formatCurrency(value: number | string | null | undefined, currency = 'USD'): string {
  const num = Number(value ?? 0);
  if (Number.isNaN(num)) return '$0.00';
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
}

export function formatWeight(kg: number | string | null | undefined): string {
  const num = Number(kg ?? 0);
  if (Number.isNaN(num)) return '0 kg';
  if (num >= 1000) return `${(num / 1000).toFixed(2)} t`;
  if (num < 1) return `${(num * 1000).toFixed(0)} g`;
  return `${num.toLocaleString('en-US', { maximumFractionDigits: 2 })} kg`;
}

export function formatPercent(value: number | string | null | undefined, decimals = 1): string {
  const num = Number(value ?? 0);
  if (Number.isNaN(num)) return '0%';
  return `${num.toFixed(decimals)}%`;
}

export function formatDate(iso: string | null | undefined): string {
  if (!iso) return '—';
  const d = new Date(iso);
  return d.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
}

export function formatDateTime(iso: string | null | undefined): string {
  if (!iso) return '—';
  const d = new Date(iso);
  return d.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function convertWeightToKg(value: number, unit: 'g' | 'kg' | 't'): number {
  if (unit === 'g') return value / 1000;
  if (unit === 't') return value * 1000;
  return value;
}

export function gradeColorClasses(grade: string): string {
  switch (grade.toLowerCase()) {
    case 'premium':
      return 'bg-forest-800 text-limepulse-300 border-forest-700';
    case 'good':
      return 'bg-sage-100 text-forest-800 border-sage-200';
    case 'average':
      return 'bg-ivory-300 text-charcoal-800 border-paper-300';
    case 'low':
      return 'bg-copper-500/15 text-copper-600 border-copper-500/30';
    case 'rejected':
      return 'bg-red-900/10 text-red-900 border-red-900/25';
    default:
      return 'bg-sage-100 text-sage-700 border-sage-200';
  }
}

export function cn(...classes: Array<string | false | null | undefined>): string {
  return classes.filter(Boolean).join(' ');
}
