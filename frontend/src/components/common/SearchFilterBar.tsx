import React from 'react';
import { Search, X } from 'lucide-react';

interface SearchFilterBarProps {
  query: string;
  onQueryChange: (value: string) => void;
  placeholder?: string;
  children?: React.ReactNode;
}

export const SearchFilterBar: React.FC<SearchFilterBarProps> = ({
  query,
  onQueryChange,
  placeholder = 'Search records...',
  children,
}) => (
  <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center">
    <div className="relative flex-1">
      <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-sage-400" />
      <input
        value={query}
        onChange={(e) => onQueryChange(e.target.value)}
        placeholder={placeholder}
        className="w-full pl-9 pr-8 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm focus:outline-none focus:ring-2 focus:ring-forest-700"
      />
      {query && (
        <button
          type="button"
          onClick={() => onQueryChange('')}
          aria-label="Clear search"
          className="absolute right-2.5 top-1/2 -translate-y-1/2 text-sage-400 hover:text-forest-900"
        >
          <X className="h-3.5 w-3.5" />
        </button>
      )}
    </div>
    {children && <div className="flex flex-wrap gap-2.5">{children}</div>}
  </div>
);
