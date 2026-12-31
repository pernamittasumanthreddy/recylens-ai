import React, { useEffect, useState } from 'react';
import { Boxes, Loader2, Package } from 'lucide-react';
import { api } from '../services/api';
import { InventoryItem, MaterialBatch, PaginatedResponse } from '../types';
import { Badge, MetricTile, PageHeader, SectionCard } from '../components/ui';
import { formatCurrency, formatWeight, gradeColorClasses } from '../utils/formatters';

export const InventoryPage: React.FC = () => {
  const [items, setItems] = useState<InventoryItem[]>([]);
  const [batches, setBatches] = useState<MaterialBatch[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get<PaginatedResponse<InventoryItem>>('/inventory/items/'),
      api.get<PaginatedResponse<MaterialBatch>>('/inventory/batches/'),
    ])
      .then(([iRes, bRes]) => {
        setItems(iRes.data.results);
        setBatches(bRes.data.results);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
      </div>
    );
  }

  const totalStock = items.reduce((s, x) => s + Number(x.quantity_kg), 0);
  const totalVal = items.reduce((s, x) => s + Number(x.estimated_total_value), 0);

  return (
    <div>
      <PageHeader
        eyebrow="Warehouse & Bay Management"
        title="Material Inventory & Batches"
        description="Real-time recycled material stock holdings, reserved allocations, and intake batches across local facilities."
      />

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
        <MetricTile
          label="Total Stock On Hand"
          value={formatWeight(totalStock)}
          accent="forest"
          icon={<Boxes className="h-4 w-4 text-forest-700" />}
        />
        <MetricTile
          label="Est. Inventory Value"
          value={formatCurrency(totalVal)}
          accent="copper"
        />
        <MetricTile
          label="Active Material Batches"
          value={String(batches.length)}
          accent="lime"
          icon={<Package className="h-4 w-4 text-forest-700" />}
        />
      </div>

      <SectionCard padded={false} className="overflow-x-auto mb-6">
        <div className="px-6 py-4 border-b border-paper-200">
          <h2 className="font-display text-lg font-semibold text-forest-900">Stock Holdings by Subtype</h2>
        </div>
        <table className="w-full text-left text-sm border-collapse min-w-[760px]">
          <thead>
            <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
              <th className="py-2.5 px-4">Material</th>
              <th className="py-2.5 px-4">Facility / Bay</th>
              <th className="py-2.5 px-4">Grade</th>
              <th className="py-2.5 px-4">On Hand</th>
              <th className="py-2.5 px-4">Available</th>
              <th className="py-2.5 px-4 text-right">Est. Value</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-paper-200">
            {items.map((item) => (
              <tr key={item.id} className="hover:bg-ivory-200/40">
                <td className="py-3 px-4">
                  <p className="font-medium text-forest-900">{item.subtype_name}</p>
                  <p className="text-xs text-sage-600">{item.category_name}</p>
                </td>
                <td className="py-3 px-4 text-xs">
                  <p className="text-forest-900">{item.center_name}</p>
                  <p className="font-mono text-sage-600">{item.storage_location}</p>
                </td>
                <td className="py-3 px-4">
                  <span
                    className={`px-2 py-0.5 text-[10px] font-mono uppercase border rounded-sm ${gradeColorClasses(
                      item.last_quality_grade
                    )}`}
                  >
                    {item.last_quality_grade}
                  </span>
                </td>
                <td className="py-3 px-4 font-mono text-xs">{formatWeight(item.quantity_kg)}</td>
                <td className="py-3 px-4 font-mono text-xs">{formatWeight(item.available_kg)}</td>
                <td className="py-3 px-4 font-mono text-sm font-semibold text-right text-forest-900">
                  {formatCurrency(item.estimated_total_value)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </SectionCard>

      <SectionCard padded={false} className="overflow-x-auto">
        <div className="px-6 py-4 border-b border-paper-200">
          <h2 className="font-display text-lg font-semibold text-forest-900">Material Batches</h2>
        </div>
        <table className="w-full text-left text-sm border-collapse min-w-[700px]">
          <thead>
            <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
              <th className="py-2.5 px-4">Batch Code</th>
              <th className="py-2.5 px-4">Material</th>
              <th className="py-2.5 px-4">Bay</th>
              <th className="py-2.5 px-4">Status</th>
              <th className="py-2.5 px-4">Weight</th>
              <th className="py-2.5 px-4 text-right">Est. Value</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-paper-200">
            {batches.map((b) => (
              <tr key={b.id}>
                <td className="py-3 px-4 font-mono text-xs font-semibold text-forest-900">
                  {b.batch_code}
                </td>
                <td className="py-3 px-4">{b.subtype_name}</td>
                <td className="py-3 px-4 font-mono text-xs text-sage-700">{b.storage_bay}</td>
                <td className="py-3 px-4">
                  <Badge variant={b.status === 'graded' || b.status === 'baled' ? 'lime' : 'sage'}>
                    {b.status}
                  </Badge>
                </td>
                <td className="py-3 px-4 font-mono text-xs">{formatWeight(b.total_weight_kg)}</td>
                <td className="py-3 px-4 font-mono text-sm font-semibold text-right">
                  {formatCurrency(b.estimated_value, b.currency)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </SectionCard>
    </div>
  );
};
