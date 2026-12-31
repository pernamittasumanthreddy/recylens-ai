import React from 'react';
import { Loader2 } from 'lucide-react';
import { SectionCard } from './index';

export interface ColumnDef<T> {
  key: string;
  header: string;
  align?: 'left' | 'right' | 'center';
  render: (row: T) => React.ReactNode;
}

interface DataTableProps<T extends { id: string }> {
  columns: ColumnDef<T>[];
  rows: T[];
  loading?: boolean;
  emptyMessage?: string;
  minWidth?: string;
}

export function DataTable<T extends { id: string }>({
  columns,
  rows,
  loading = false,
  emptyMessage = 'No records found.',
  minWidth = 'min-w-[680px]',
}: DataTableProps<T>) {
  return (
    <SectionCard padded={false} className="overflow-x-auto">
      {loading ? (
        <div className="flex justify-center py-14">
          <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
        </div>
      ) : rows.length === 0 ? (
        <div className="py-12 px-6 text-center text-sm text-sage-600">{emptyMessage}</div>
      ) : (
        <table className={`w-full text-left text-sm border-collapse ${minWidth}`}>
          <thead>
            <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase tracking-wider text-sage-700">
              {columns.map((col) => (
                <th
                  key={col.key}
                  className={`py-3 px-4 ${
                    col.align === 'right' ? 'text-right' : col.align === 'center' ? 'text-center' : ''
                  }`}
                >
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-paper-200">
            {rows.map((row) => (
              <tr key={row.id} className="hover:bg-ivory-200/45 transition-colors">
                {columns.map((col) => (
                  <td
                    key={col.key}
                    className={`py-3 px-4 ${
                      col.align === 'right' ? 'text-right' : col.align === 'center' ? 'text-center' : ''
                    }`}
                  >
                    {col.render(row)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </SectionCard>
  );
}
