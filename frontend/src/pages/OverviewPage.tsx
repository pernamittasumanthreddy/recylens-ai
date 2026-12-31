import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  ArrowRight,
  Award,
  Cpu,
  Leaf,
  Loader2,
  Scale,
  ScanLine,
  TrendingUp,
} from 'lucide-react';
import { api } from '../services/api';
import { DashboardOverview } from '../types';
import { Badge, MetricTile, PageHeader, SectionCard } from '../components/ui';
import {
  formatCurrency,
  formatDateTime,
  formatPercent,
  formatWeight,
  gradeColorClasses,
} from '../utils/formatters';

export const OverviewPage: React.FC = () => {
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<DashboardOverview>('/analytics/overview/')
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-24 text-sage-600 gap-2">
        <Loader2 className="h-5 w-5 animate-spin" />
        <span className="font-mono text-xs uppercase tracking-widest">Loading live metrics...</span>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="p-8 text-center text-sage-600">
        Unable to load dashboard analytics from the local backend.
      </div>
    );
  }

  const { kpis, model_summary } = data;

  return (
    <div>
      <PageHeader
        eyebrow="Operations Command Center"
        title="Recovery Intelligence Overview"
        description="Live database metrics across material intake, CNN classification confidence, quality grading, and local regression valuations."
        actions={
          <Link
            to="/analyze"
            className="inline-flex items-center gap-2 bg-copper-500 hover:bg-copper-600 text-ivory-50 px-4 py-2.5 rounded-sm text-sm font-medium transition-colors"
          >
            <ScanLine className="h-4 w-4" /> Analyze New Material
          </Link>
        }
      />

      {/* Asymmetric Primary KPI Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
        <MetricTile
          label="Total Est. Recovery Value"
          value={formatCurrency(kpis.total_estimated_value)}
          sublabel={`Gross: ${formatCurrency(kpis.total_gross_value)}`}
          accent="copper"
          icon={<TrendingUp className="h-4 w-4 text-copper-500" />}
        />
        <MetricTile
          label="Materials Analyzed"
          value={kpis.total_assessments.toLocaleString()}
          sublabel={`Avg confidence: ${formatPercent(kpis.avg_classification_confidence)}`}
          accent="forest"
          icon={<ScanLine className="h-4 w-4 text-forest-700" />}
        />
        <MetricTile
          label="Weight Processed"
          value={formatWeight(kpis.total_weight_kg)}
          sublabel={`Recoverable: ${formatWeight(kpis.total_recoverable_kg)}`}
          accent="lime"
          icon={<Scale className="h-4 w-4 text-forest-700" />}
        />
        <MetricTile
          label="Avg Quality Score"
          value={`${kpis.avg_quality_score.toFixed(1)} / 100`}
          sublabel={`Est. CO₂e saved: ${Math.round(kpis.estimated_co2e_saved_kg).toLocaleString()} kg`}
          accent="neutral"
          icon={<Leaf className="h-4 w-4 text-forest-600" />}
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 mb-6">
        <SectionCard className="lg:col-span-8">
          <div className="flex items-center justify-between mb-5">
            <div>
              <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-600">
                30-Day Valuation Ledger
              </p>
              <h2 className="font-display text-xl font-semibold text-forest-900 mt-0.5">
                Estimated Recovery Value Trend
              </h2>
            </div>
            <Badge variant="lime">Live DB</Badge>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.value_trends}>
                <defs>
                  <linearGradient id="valueGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#224334" stopOpacity={0.32} />
                    <stop offset="95%" stopColor="#224334" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#DFD6C0" />
                <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#5D7061' }} />
                <YAxis tick={{ fontSize: 11, fill: '#5D7061' }} tickFormatter={(v) => `$${v}`} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#12261E',
                    borderColor: '#224334',
                    color: '#F6F2E9',
                    fontSize: '12px',
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="value"
                  name="Net Value (USD)"
                  stroke="#173127"
                  strokeWidth={2.2}
                  fill="url(#valueGrad)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </SectionCard>

        <SectionCard className="lg:col-span-4 flex flex-col">
          <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-600">
            Distribution
          </p>
          <h2 className="font-display text-xl font-semibold text-forest-900 mt-0.5 mb-4">
            Value by Material Category
          </h2>
          <div className="flex-1 min-h-[220px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.category_distribution} layout="vertical" margin={{ left: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#DFD6C0" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 10, fill: '#5D7061' }} />
                <YAxis
                  dataKey="name"
                  type="category"
                  width={95}
                  tick={{ fontSize: 11, fill: '#173127' }}
                />
                <Tooltip
                  formatter={(v: number) => formatCurrency(v)}
                  contentStyle={{
                    backgroundColor: '#12261E',
                    borderColor: '#224334',
                    color: '#F6F2E9',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="total_value" radius={[0, 3, 3, 0]}>
                  {data.category_distribution.map((entry, idx) => (
                    <Cell key={idx} fill={entry.color || '#224334'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </SectionCard>
      </div>

      {/* Bottom Intelligence Split */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Recent Analyses */}
        <SectionCard className="lg:col-span-7" padded={false}>
          <div className="px-6 py-4 border-b border-paper-200 flex items-center justify-between">
            <h2 className="font-display text-lg font-semibold text-forest-900">
              Recent Analysis Activity
            </h2>
            <Link
              to="/history"
              className="text-xs font-mono uppercase tracking-wider text-copper-500 hover:underline flex items-center gap-1"
            >
              View All <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
          <div className="divide-y divide-paper-200">
            {data.recent_activity.map((item) => (
              <Link
                key={item.id}
                to={`/assessments/${item.id}`}
                className="flex items-center justify-between gap-4 px-6 py-3.5 hover:bg-ivory-200/60 transition-colors"
              >
                <div className="flex items-center gap-3.5 min-w-0">
                  {item.image_url ? (
                    <img
                      src={item.image_url}
                      alt={item.subtype_name}
                      className="h-11 w-11 rounded-sm object-cover border border-paper-300 shrink-0"
                    />
                  ) : (
                    <div className="h-11 w-11 rounded-sm bg-sage-100 border border-sage-200 shrink-0" />
                  )}
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-forest-900 truncate">
                      {item.subtype_name}
                    </p>
                    <p className="font-mono text-[10px] text-sage-600 mt-0.5">
                      {item.reference_code} &bull; {formatWeight(item.net_weight_kg)} &bull;{' '}
                      {formatDateTime(item.created_at)}
                    </p>
                  </div>
                </div>
                <div className="text-right shrink-0">
                  <p className="font-mono text-sm font-semibold text-forest-900">
                    {formatCurrency(item.estimated_net_value, item.currency)}
                  </p>
                  <span
                    className={`inline-block mt-1 px-1.5 py-0.5 text-[9px] font-mono uppercase border rounded-sm ${gradeColorClasses(
                      item.quality_grade
                    )}`}
                  >
                    {item.quality_grade}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </SectionCard>

        {/* Right Column: High-Value + Model Health */}
        <div className="lg:col-span-5 space-y-5">
          <SectionCard>
            <div className="flex items-center justify-between mb-3">
              <h2 className="font-display text-lg font-semibold text-forest-900 flex items-center gap-2">
                <Award className="h-4 w-4 text-copper-500" /> High-Value Discoveries
              </h2>
            </div>
            <div className="space-y-2.5">
              {data.high_value_discoveries.slice(0, 4).map((item) => (
                <Link
                  key={item.id}
                  to={`/assessments/${item.id}`}
                  className="flex items-center justify-between p-2.5 bg-ivory-200/70 hover:bg-sage-100 border border-paper-200 rounded-sm transition-colors"
                >
                  <div className="min-w-0">
                    <p className="text-xs font-semibold text-forest-900 truncate">{item.title}</p>
                    <p className="font-mono text-[10px] text-sage-600">
                      {item.category_name} &bull; {formatWeight(item.net_weight_kg)}
                    </p>
                  </div>
                  <span className="font-mono text-xs font-bold text-copper-600 shrink-0 ml-2">
                    {formatCurrency(item.estimated_net_value)}
                  </span>
                </Link>
              ))}
            </div>
          </SectionCard>

          <div className="bg-forest-900 text-ivory-50 border border-forest-700 rounded-sm p-5">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <Cpu className="h-4 w-4 text-limepulse-300" />
                <span className="font-mono text-[10px] uppercase tracking-[0.2em] text-limepulse-300">
                  Local AI Model Status
                </span>
              </div>
              <Link to="/models" className="text-xs text-sage-200 hover:text-limepulse-300">
                Inspect &rarr;
              </Link>
            </div>
            <div className="space-y-2.5 text-xs">
              <div className="flex items-center justify-between border-b border-forest-700 pb-2">
                <span className="text-sage-200">CNN Hybrid Classifier</span>
                <span className="font-mono text-ivory-50">
                  {model_summary.classification_accuracy != null
                    ? `${(model_summary.classification_accuracy * 100).toFixed(1)}% Acc`
                    : 'Untrained'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sage-200">
                  {model_summary.regression_algorithm || 'Regressor'}
                </span>
                <span className="font-mono text-limepulse-300">
                  {model_summary.regression_r2 != null
                    ? `R² ${model_summary.regression_r2.toFixed(4)}`
                    : 'Formula'}
                </span>
              </div>
              {(model_summary.classification_is_dev || model_summary.regression_is_dev) && (
                <p className="text-[10px] text-copper-400 font-mono pt-1">
                  Note: Active models use labelled development training data.
                </p>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
