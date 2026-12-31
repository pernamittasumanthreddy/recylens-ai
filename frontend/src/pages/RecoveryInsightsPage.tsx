import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Loader2 } from 'lucide-react';
import { api } from '../services/api';
import { DashboardOverview } from '../types';
import { PageHeader, SectionCard } from '../components/ui';
import { formatCurrency } from '../utils/formatters';

const PIE_COLORS = ['#173127', '#B8734A', '#4E7A74', '#96C23D', '#8E7351', '#5D6659'];

export const RecoveryInsightsPage: React.FC = () => {
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<DashboardOverview>('/analytics/overview/')
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading || !data) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
      </div>
    );
  }

  return (
    <div>
      <PageHeader
        eyebrow="Circular Recovery Analytics"
        title="Recovery Insights & Quality Trends"
        description="Analyze recommended recovery pathways, quality tier distributions, and category-level average grading performance."
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <SectionCard>
          <h2 className="font-display text-xl font-semibold text-forest-900 mb-4">
            Recommended Recovery Methods
          </h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.recovery_breakdown}
                  dataKey="count"
                  nameKey="label"
                  innerRadius={58}
                  outerRadius={96}
                  paddingAngle={2}
                >
                  {data.recovery_breakdown.map((_, i) => (
                    <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs mt-2">
            {data.recovery_breakdown.map((r, i) => (
              <div key={r.method} className="flex items-center justify-between gap-2 bg-ivory-200/70 px-2.5 py-1.5 rounded-sm">
                <span className="flex items-center gap-1.5 truncate">
                  <span
                    className="h-2.5 w-2.5 rounded-full shrink-0"
                    style={{ backgroundColor: PIE_COLORS[i % PIE_COLORS.length] }}
                  />
                  {r.label}
                </span>
                <span className="font-mono font-semibold">{r.count}</span>
              </div>
            ))}
          </div>
        </SectionCard>

        <SectionCard>
          <h2 className="font-display text-xl font-semibold text-forest-900 mb-4">
            Quality Grade Distribution
          </h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.quality_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#DFD6C0" />
                <XAxis dataKey="label" tick={{ fontSize: 12, fill: '#173127' }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#5D7061' }} />
                <Tooltip />
                <Bar dataKey="count" name="Assessments" fill="#224334" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </SectionCard>
      </div>

      <SectionCard padded={false} className="overflow-x-auto">
        <div className="px-6 py-4 border-b border-paper-200">
          <h2 className="font-display text-lg font-semibold text-forest-900">
            Category Performance Matrix
          </h2>
        </div>
        <table className="w-full text-left text-sm border-collapse min-w-[680px]">
          <thead>
            <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
              <th className="py-3 px-4">Category</th>
              <th className="py-3 px-4">Assessments</th>
              <th className="py-3 px-4">Total Weight (kg)</th>
              <th className="py-3 px-4">Avg Quality Score</th>
              <th className="py-3 px-4 text-right">Est. Recovery Value</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-paper-200 font-mono text-xs">
            {data.category_distribution.map((row) => (
              <tr key={row.code}>
                <td className="py-3 px-4 font-sans font-medium text-forest-900 flex items-center gap-2">
                  <span
                    className="h-2.5 w-2.5 rounded-full"
                    style={{ backgroundColor: row.color }}
                  />
                  {row.name}
                </td>
                <td className="py-3 px-4">{row.count}</td>
                <td className="py-3 px-4">{row.total_weight_kg.toLocaleString()}</td>
                <td className="py-3 px-4">{row.avg_quality.toFixed(1)} / 100</td>
                <td className="py-3 px-4 text-right font-semibold text-forest-900">
                  {formatCurrency(row.total_value)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </SectionCard>
    </div>
  );
};
