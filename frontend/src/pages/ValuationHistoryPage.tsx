import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Download, Search, Loader2 } from 'lucide-react';
import { api, downloadAuthenticatedFile } from '../services/api';
import { AssessmentListItem, PaginatedResponse } from '../types';
import { Button, PageHeader, SectionCard } from '../components/ui';
import {
  formatCurrency,
  formatDateTime,
  formatWeight,
  gradeColorClasses,
} from '../utils/formatters';

export const ValuationHistoryPage: React.FC = () => {
  const [items, setItems] = useState<AssessmentListItem[]>([]);
  const [count, setCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');

  useEffect(() => {
    setLoading(true);
    const params: Record<string, string> = {};
    if (search) params.search = search;
    if (categoryFilter) params['category__code'] = categoryFilter;
    api
      .get<PaginatedResponse<AssessmentListItem>>('/valuation/assessments/', { params })
      .then((res) => {
        setItems(res.data.results);
        setCount(res.data.count);
      })
      .finally(() => setLoading(false));
  }, [search, categoryFilter]);

  return (
    <div>
      <PageHeader
        eyebrow="Historical Valuation Archive"
        title="Valuation History"
        description={`${count} recyclable material assessments recorded in the local database.`}
        actions={
          <>
            <Button
              variant="outline"
              size="sm"
              icon={<Download className="h-3.5 w-3.5" />}
              onClick={() => downloadAuthenticatedFile('/reports/export/csv/', 'RecycLens-Assessments.csv')}
            >
              Export CSV
            </Button>
            <Button
              variant="secondary"
              size="sm"
              icon={<Download className="h-3.5 w-3.5" />}
              onClick={() => downloadAuthenticatedFile('/reports/export/excel/', 'RecycLens-Assessments.xlsx')}
            >
              Export Excel
            </Button>
          </>
        }
      />

      <SectionCard className="mb-5">
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-sage-400" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by reference code, title, material..."
              className="w-full pl-9 pr-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
            />
          </div>
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
          >
            <option value="">All Categories</option>
            <option value="plastic">Plastic</option>
            <option value="metals">Metals</option>
            <option value="paper">Paper &amp; Cardboard</option>
            <option value="glass">Glass</option>
            <option value="electronic_waste">Electronic Waste</option>
            <option value="other_recyclables">Other Recyclables</option>
          </select>
        </div>
      </SectionCard>

      <SectionCard padded={false} className="overflow-x-auto">
        {loading ? (
          <div className="flex justify-center py-16">
            <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
          </div>
        ) : (
          <table className="w-full text-left border-collapse min-w-[820px]">
            <thead>
              <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase tracking-wider text-sage-700">
                <th className="py-3 px-4">Specimen</th>
                <th className="py-3 px-4">Category / Subtype</th>
                <th className="py-3 px-4">Confidence</th>
                <th className="py-3 px-4">Quality</th>
                <th className="py-3 px-4">Net Weight</th>
                <th className="py-3 px-4 text-right">Net Value</th>
                <th className="py-3 px-4">Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-paper-200 text-sm">
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-ivory-200/50 transition-colors">
                  <td className="py-3 px-4">
                    <Link to={`/assessments/${item.id}`} className="flex items-center gap-3 group">
                      {item.image_url ? (
                        <img
                          src={item.image_url}
                          alt={item.subtype_name}
                          className="h-10 w-10 rounded-sm object-cover border border-paper-300 shrink-0"
                        />
                      ) : (
                        <div className="h-10 w-10 rounded-sm bg-sage-100 shrink-0" />
                      )}
                      <div>
                        <p className="font-mono text-xs font-semibold text-forest-900 group-hover:text-copper-600">
                          {item.reference_code}
                        </p>
                        <p className="text-xs text-sage-600 truncate max-w-[180px]">{item.title}</p>
                      </div>
                    </Link>
                  </td>
                  <td className="py-3 px-4">
                    <p className="font-medium text-forest-900">{item.subtype_name}</p>
                    <p className="text-xs text-sage-600">{item.category_name}</p>
                  </td>
                  <td className="py-3 px-4 font-mono text-xs">
                    {(item.classification_confidence * 100).toFixed(1)}%
                  </td>
                  <td className="py-3 px-4">
                    <span
                      className={`inline-block px-2 py-0.5 text-[10px] font-mono uppercase rounded-sm border ${gradeColorClasses(
                        item.quality_grade
                      )}`}
                    >
                      {item.quality_grade} ({item.quality_score})
                    </span>
                  </td>
                  <td className="py-3 px-4 font-mono text-xs">{formatWeight(item.net_weight_kg)}</td>
                  <td className="py-3 px-4 font-mono text-sm font-semibold text-forest-900 text-right">
                    {formatCurrency(item.estimated_net_value, item.currency)}
                  </td>
                  <td className="py-3 px-4 text-xs text-sage-600">{formatDateTime(item.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </SectionCard>
    </div>
  );
};
