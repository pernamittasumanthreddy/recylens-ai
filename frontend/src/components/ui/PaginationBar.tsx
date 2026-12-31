import React from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { Button } from './index';

interface PaginationBarProps {
  currentPage: number;
  totalPages: number;
  totalCount: number;
  onPageChange: (page: number) => void;
}

export const PaginationBar: React.FC<PaginationBarProps> = ({
  currentPage,
  totalPages,
  totalCount,
  onPageChange,
}) => {
  if (totalPages <= 1) return null;
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 px-4 py-3 border-t border-paper-200 bg-ivory-200/50 text-xs">
      <span className="font-mono text-sage-700">
        Page <strong className="text-forest-900">{currentPage}</strong> of{' '}
        <strong className="text-forest-900">{totalPages}</strong> &bull; {totalCount.toLocaleString()} records
      </span>
      <div className="flex items-center gap-2">
        <Button
          size="sm"
          variant="outline"
          disabled={currentPage <= 1}
          icon={<ChevronLeft className="h-3.5 w-3.5" />}
          onClick={() => onPageChange(currentPage - 1)}
        >
          Prev
        </Button>
        <Button
          size="sm"
          variant="outline"
          disabled={currentPage >= totalPages}
          onClick={() => onPageChange(currentPage + 1)}
        >
          Next <ChevronRight className="h-3.5 w-3.5" />
        </Button>
      </div>
    </div>
  );
};
