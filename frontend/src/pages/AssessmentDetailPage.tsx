import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Download, Edit3, Info, Loader2 } from 'lucide-react';
import { api, downloadAuthenticatedFile, getApiErrorMessage } from '../services/api';
import { AssessmentDetail, MaterialCategory } from '../types';
import { Badge, Button, PageHeader, SectionCard } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { formatCurrency, formatDateTime, formatWeight, gradeColorClasses } from '../utils/formatters';

export const AssessmentDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { hasRole } = useAuth();
  const toast = useToast();
  const [data, setData] = useState<AssessmentDetail | null>(null);
  const [categories, setCategories] = useState<MaterialCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [catCode, setCatCode] = useState('');
  const [subCode, setSubCode] = useState('');
  const [comment, setComment] = useState('');
  const [saving, setSaving] = useState(false);

  const load = () => {
    if (!id) return;
    setLoading(true);
    api
      .get<AssessmentDetail>(`/valuation/assessments/${id}/`)
      .then((res) => {
        setData(res.data);
        setCatCode(res.data.category_code);
        setSubCode(res.data.subtype_code);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
    api.get<MaterialCategory[]>('/materials/categories/').then((r) => setCategories(r.data));
  }, [id]);

  const handleCorrect = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!data) return;
    setSaving(true);
    try {
      const res = await api.post<AssessmentDetail>(
        `/valuation/assessments/${data.id}/correct_classification/`,
        { category_code: catCode, subtype_code: subCode, comment }
      );
      setData(res.data);
      setEditing(false);
      toast.push('success', 'Classification Corrected', 'Valuation recalculated and feedback logged.');
    } catch (err) {
      toast.push('error', 'Correction failed', getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
      </div>
    );
  }
  if (!data) {
    return <div className="p-8 text-center text-sage-600">Assessment not found.</div>;
  }

  const canCorrect = hasRole(['super_admin', 'recycling_center_manager', 'material_inspector']);
  const selectedCat = categories.find((c) => c.code === catCode);

  return (
    <div>
      <Link
        to="/history"
        className="inline-flex items-center gap-1.5 text-xs font-mono uppercase tracking-wider text-sage-600 hover:text-forest-900 mb-3"
      >
        <ArrowLeft className="h-3.5 w-3.5" /> Back to History
      </Link>

      <PageHeader
        eyebrow={`${data.reference_code} • ${formatDateTime(data.created_at)}`}
        title={data.title || data.subtype_name}
        description={`${data.category_name} — ${data.subtype_name} | Assessed by ${data.user_name}`}
        actions={
          <>
            {canCorrect && (
              <Button
                variant="outline"
                size="sm"
                icon={<Edit3 className="h-3.5 w-3.5" />}
                onClick={() => setEditing((v) => !v)}
              >
                Correct Classification
              </Button>
            )}
            <Button
              variant="copper"
              size="sm"
              icon={<Download className="h-3.5 w-3.5" />}
              onClick={() =>
                downloadAuthenticatedFile(
                  `/reports/assessments/${data.id}/pdf/`,
                  `RecycLens-${data.reference_code}.pdf`
                )
              }
            >
              Export PDF Report
            </Button>
          </>
        }
      />

      {editing && (
        <SectionCard className="mb-6 border-copper-500/50 bg-ivory-200/70">
          <h3 className="font-display text-lg font-semibold text-forest-900 mb-3">
            Inspector Classification Override
          </h3>
          <form onSubmit={handleCorrect} className="grid grid-cols-1 sm:grid-cols-4 gap-3 items-end">
            <div>
              <label className="block text-[11px] text-sage-700 mb-1">Category</label>
              <select
                value={catCode}
                onChange={(e) => {
                  const next = e.target.value;
                  setCatCode(next);
                  const found = categories.find((c) => c.code === next);
                  if (found?.subtypes[0]) setSubCode(found.subtypes[0].code);
                }}
                className="w-full px-3 py-2 bg-ivory-50 border border-paper-300 rounded-sm text-sm"
              >
                {categories.map((c) => (
                  <option key={c.code} value={c.code}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[11px] text-sage-700 mb-1">Subtype</label>
              <select
                value={subCode}
                onChange={(e) => setSubCode(e.target.value)}
                className="w-full px-3 py-2 bg-ivory-50 border border-paper-300 rounded-sm text-sm"
              >
                {selectedCat?.subtypes.map((s) => (
                  <option key={s.code} value={s.code}>
                    {s.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[11px] text-sage-700 mb-1">Reason / Feedback</label>
              <input
                value={comment}
                onChange={(e) => setComment(e.target.value)}
                placeholder="Verified resin code manually"
                className="w-full px-3 py-2 bg-ivory-50 border border-paper-300 rounded-sm text-sm"
              />
            </div>
            <Button type="submit" loading={saving}>
              Save &amp; Recalculate
            </Button>
          </form>
        </SectionCard>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 space-y-5">
          <SectionCard padded={false} className="overflow-hidden">
            {data.image_url ? (
              <img
                src={data.image_url}
                alt={data.subtype_name}
                className="w-full h-72 object-cover"
              />
            ) : (
              <div className="h-56 bg-sage-100 flex items-center justify-center text-sage-600 text-sm">
                No image stored
              </div>
            )}
            <div className="p-4 border-t border-paper-200 flex flex-wrap gap-2 justify-between text-xs font-mono text-sage-600">
              <span>{data.image?.original_filename || 'Specimen'}</span>
              <span>
                {data.image?.width}×{data.image?.height}px
              </span>
            </div>
          </SectionCard>

          <SectionCard>
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-600 mb-3">
              Quality Assessment Breakdown
            </p>
            <div className="flex items-center justify-between mb-3">
              <span className="font-display text-2xl text-forest-900">
                {data.quality.overall_score} / 100
              </span>
              <span
                className={`px-2 py-0.5 text-xs font-mono uppercase rounded-sm border ${gradeColorClasses(
                  data.quality.quality_grade
                )}`}
              >
                {data.quality.quality_grade}
              </span>
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div className="p-2.5 bg-ivory-200 rounded-sm">Contamination: {data.quality.contamination_pct}%</div>
              <div className="p-2.5 bg-ivory-200 rounded-sm">Moisture: {data.quality.moisture_level}%</div>
              <div className="p-2.5 bg-ivory-200 rounded-sm">Est. Purity: {data.quality.estimated_purity_pct}%</div>
              <div className="p-2.5 bg-ivory-200 rounded-sm">Surface: {data.quality.surface_condition}</div>
            </div>
            <p className="text-[11px] text-sage-600 mt-3 flex items-start gap-1.5">
              <Info className="h-3.5 w-3.5 shrink-0 mt-0.5" />
              <span>{data.quality.data_provenance_notice}</span>
            </p>
          </SectionCard>
        </div>

        <div className="lg:col-span-7 space-y-5">
          <div className="bg-forest-900 text-ivory-50 p-6 rounded-sm border border-forest-700">
            <div className="flex flex-wrap justify-between gap-4">
              <div>
                <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-limepulse-300">
                  Estimated Net Recovery Value
                </p>
                <p className="font-display text-4xl font-semibold mt-1">
                  {formatCurrency(data.valuation.estimated_net_recovery_value, data.currency)}
                </p>
                <p className="font-mono text-xs text-sage-200 mt-1">
                  Uncertainty Range: {formatCurrency(data.valuation.confidence_range_low)} &ndash;{' '}
                  {formatCurrency(data.valuation.confidence_range_high)}
                </p>
              </div>
              <div className="flex flex-col items-end gap-2">
                <Badge variant="lime">{data.valuation.model_algorithm}</Badge>
                {data.was_manually_corrected && <Badge variant="copper">Manually Verified</Badge>}
              </div>
            </div>
          </div>

          <SectionCard>
            <h3 className="font-display text-lg font-semibold text-forest-900 mb-3">
              Valuation Ledger Components
            </h3>
            <div className="divide-y divide-paper-200 text-sm">
              {[
                ['Entered Weight', `${data.quantity.entered_value} ${data.quantity.entered_unit}`],
                ['Net Weight (After Packaging)', formatWeight(data.quantity.net_weight_kg)],
                ['Recoverable Weight', `${formatWeight(data.valuation.recoverable_weight_kg)} (${data.valuation.recoverable_pct}%)`],
                ['Material Loss', formatWeight(data.valuation.material_loss_kg)],
                ['Base Local Material Rate', `$${data.valuation.base_material_rate_per_kg}/kg (${data.valuation.rate_source})`],
                ['Quality Multiplier', `${data.valuation.quality_multiplier}×`],
                ['Quality-Adjusted Rate', `$${data.valuation.quality_adjusted_rate_per_kg}/kg`],
                ['Gross Material Value', formatCurrency(data.valuation.gross_material_value)],
                ['Processing Cost', `- ${formatCurrency(data.valuation.processing_cost)}`],
              ].map(([k, v]) => (
                <div key={k} className="flex justify-between gap-4 py-2.5">
                  <span className="text-sage-700">{k}</span>
                  <span className="font-mono text-forest-900 font-medium text-right">{v}</span>
                </div>
              ))}
            </div>
          </SectionCard>

          <SectionCard>
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-copper-500">
              Recovery Recommendation
            </p>
            <h3 className="font-display text-xl font-semibold text-forest-900 mt-1">
              {data.recommendation.method_label}
            </h3>
            <p className="text-sm text-charcoal-700 mt-2 leading-relaxed">{data.recommendation.reason}</p>
            {data.recommendation.downstream_applications.length > 0 && (
              <div className="flex flex-wrap gap-2 mt-4">
                {data.recommendation.downstream_applications.map((app) => (
                  <Badge key={app} variant="sage">
                    {app}
                  </Badge>
                ))}
              </div>
            )}
          </SectionCard>
        </div>
      </div>
    </div>
  );
};
