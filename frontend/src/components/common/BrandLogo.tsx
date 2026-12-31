import React from 'react';
import { cn } from '../../utils/formatters';

interface BrandLogoProps {
  variant?: 'light' | 'dark';
  compact?: boolean;
  className?: string;
}

export const BrandLogo: React.FC<BrandLogoProps> = ({ variant = 'dark', compact = false, className }) => {
  const textColor = variant === 'light' ? 'text-ivory-50' : 'text-forest-900';
  const subColor = variant === 'light' ? 'text-sage-200' : 'text-sage-600';
  return (
    <div className={cn('inline-flex items-center gap-2.5 select-none', className)}>
      <div className="relative flex h-9 w-9 items-center justify-center rounded-sm bg-forest-800 border border-forest-600 shadow-subtle">
        <svg viewBox="0 0 32 32" className="h-5 w-5" fill="none" aria-hidden="true">
          <circle cx="16" cy="16" r="10.5" stroke="#B7DF5E" strokeWidth="1.75" strokeDasharray="48 16" />
          <path
            d="M11 19.5L15.5 11.5L21 19.5H11Z"
            stroke="#F6F2E9"
            strokeWidth="1.6"
            strokeLinejoin="round"
          />
          <circle cx="16" cy="16.5" r="2.1" fill="#D28F64" />
        </svg>
        <span className="absolute -bottom-0.5 -right-0.5 h-2 w-2 rounded-full bg-limepulse-400" />
      </div>
      {!compact && (
        <div className="flex flex-col leading-none">
          <span className={cn('font-display text-lg font-semibold tracking-tight', textColor)}>
            RecycLens <span className="text-copper-500 font-sans text-xs font-bold tracking-widest ml-0.5">AI</span>
          </span>
          <span className={cn('font-mono text-[9px] uppercase tracking-[0.2em] mt-1', subColor)}>
            Intelligence Lab
          </span>
        </div>
      )}
    </div>
  );
};
