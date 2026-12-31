import React from 'react';
import { cn } from '../../utils/formatters';

export interface TabItem<T extends string> {
  id: T;
  label: string;
  count?: number;
  icon?: React.ReactNode;
}

export function Tabs<T extends string>({
  items,
  active,
  onChange,
  className,
}: {
  items: TabItem<T>[];
  active: T;
  onChange: (id: T) => void;
  className?: string;
}) {
  return (
    <div role="tablist" className={cn('flex flex-wrap gap-2', className)}>
      {items.map((item) => {
        const isSelected = item.id === active;
        return (
          <button
            key={item.id}
            role="tab"
            type="button"
            aria-selected={isSelected}
            onClick={() => onChange(item.id)}
            className={cn(
              'inline-flex items-center gap-2 px-4 py-2 text-xs font-mono uppercase tracking-wider rounded-sm border transition-colors',
              isSelected
                ? 'bg-forest-800 text-ivory-50 border-forest-800'
                : 'bg-ivory-50 text-forest-900 border-paper-300 hover:bg-sage-100'
            )}
          >
            {item.icon}
            <span>{item.label}</span>
            {typeof item.count === 'number' && (
              <span className={cn('px-1.5 py-0.5 rounded-sm text-[10px]', isSelected ? 'bg-forest-700' : 'bg-ivory-200')}>
                {item.count}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
