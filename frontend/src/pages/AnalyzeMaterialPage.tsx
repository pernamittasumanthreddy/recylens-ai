import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  AlertTriangle,
  CheckCircle2,
  Download,
  FileImage,
  Info,
  Loader2,
  Scale,
  ScanLine,
  Sparkles,
  Upload,
} from 'lucide-react';
import { api, downloadAuthenticatedFile, getApiErrorMessage } from '../services/api';
import { AssessmentDetail, MaterialCategory } from '../types';
import { Badge, Button, PageHeader, SectionCard } from '../components/ui';
import { useToast } from '../context/ToastContext';
import {
  convertWeightToKg,
  formatCurrency,
  formatPercent,
  formatWeight,
  gradeColorClasses,
} from '../utils/formatters';

const PIPELINE_STAGES = [
  'Image Uploaded & Validated',
  'OpenCV Preprocessing',
  'CNN + Descriptor Classification',
  'Quality & Contamination Assessment',
  'Regression Recovery Valuation',
  'Final Valuation Saved',
];

export const AnalyzeMaterialPage: React.FC = () => {
  const toast = useToast();
  const [categories, setCategories] = useState<MaterialCategory[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  const [title, setTitle] = useState('');
  const [weightValue, setWeightValue] = useState('50');
  const [weightUnit, setWeightUnit] = useState<'g' | 'kg' | 't'>('kg');
  const [packagingWeightKg, setPackagingWeightKg] = useState('0');
  const [itemCount, setItemCount] = useState('12');
  const [dimensionsText, setDimensionsText] = useState('');

  const [contaminationPct, setContaminationPct] = useState('8');
  const [dirtDustLevel, setDirtDustLevel] = useState('10');
  const [moistureLevel, setMoistureLevel] = useState('5');
  const [damageLevel, setDamageLevel] = useState('10');
  const [estimatedPurityPct, setEstimatedPurityPct] = useState('90');
  const [surfaceCondition, setSurfaceCondition] = useState('good');
  const [mixedMaterials, setMixedMaterials] = useState(false);
  const [reusableCondition, setReusableCondition] = useState(false);
  const [measuredPhysically, setMeasuredPhysically] = useState(false);
  const [overrideCategory, setOverrideCategory] = useState('');
  const [overrideSubtype, setOverrideSubtype] = useState('');
  const [notes, setNotes] = useState('');

  const [analyzing, setAnalyzing] = useState(false);
  const [activeStageIdx, setActiveStageIdx] = useState(-1);
  const [result, setResult] = useState<AssessmentDetail | null>(null);

  useEffect(() => {
    api.get<MaterialCategory[]>('/materials/categories/').then((res) => setCategories(res.data));
  }, []);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const handleFileChange = (f: File | null) => {
    if (!f) return;
    const ext = f.name.split('.').pop()?.toLowerCase() || '';
    if (!['jpg', 'jpeg', 'png', 'webp'].includes(ext)) {
      toast.push('error', 'Unsupported format', 'Please upload JPG, JPEG, PNG, or WEBP.');
      return;
    }
    if (f.size > 15 * 1024 * 1024) {
      toast.push('error', 'File too large', 'Maximum allowed image size is 15 MB.');
      return;
    }
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setFile(f);
    setPreviewUrl(URL.createObjectURL(f));
    setResult(null);
  };

  const netWeightPreview = Math.max(
    0,
    convertWeightToKg(Number(weightValue) || 0, weightUnit) - (Number(packagingWeightKg) || 0)
  );

  const selectedCatObj = categories.find((c) => c.code === overrideCategory);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      toast.push('warning', 'Image Required', 'Upload a recyclable material photo first.');
      return;
    }
    setAnalyzing(true);
    setActiveStageIdx(0);
    setResult(null);

    const fd = new FormData();
    fd.append('image', file);
    if (title) fd.append('title', title);
    fd.append('weight_value', weightValue);
    fd.append('weight_unit', weightUnit);
    fd.append('packaging_weight_kg', packagingWeightKg);
    fd.append('item_count', itemCount);
    if (dimensionsText) fd.append('dimensions_text', dimensionsText);
    fd.append('contamination_pct', contaminationPct);
    fd.append('dirt_dust_level', dirtDustLevel);
    fd.append('moisture_level', moistureLevel);
    fd.append('damage_level', damageLevel);
    fd.append('estimated_purity_pct', estimatedPurityPct);
    fd.append('surface_condition', surfaceCondition);
    fd.append('mixed_materials_detected', String(mixedMaterials));
    fd.append('reusable_condition', String(reusableCondition));
    fd.append('measured_physically', String(measuredPhysically));
    if (overrideCategory) fd.append('override_category', overrideCategory);
    if (overrideSubtype) fd.append('override_subtype', overrideSubtype);
    if (notes) fd.append('notes', notes);

    try {
      setActiveStageIdx(1);
      const res = await api.post<AssessmentDetail>('/valuation/analyze/', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setActiveStageIdx(5);
      setResult(res.data);
      toast.push(
        'success',
        'Valuation Complete',
        `${res.data.reference_code} estimated at ${formatCurrency(res.data.estimated_net_value)}`
      );
    } catch (err) {
      setActiveStageIdx(-1);
      toast.push('error', 'Analysis Failed', getApiErrorMessage(err));
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div>
      <PageHeader
        eyebrow="Computer Vision Valuation Workspace"
        title="Analyze Recyclable Material"
        description="Upload a specimen image, specify quantity and physical quality observations, and execute the full local CNN + regression valuation pipeline."
      />

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
        {/* LEFT PANEL: Upload + Inputs */}
        <form onSubmit={handleAnalyze} className="xl:col-span-5 space-y-5">
          <SectionCard>
            <div className="flex items-center justify-between mb-3">
              <span className="font-mono text-[10px] uppercase tracking-[0.18em] text-forest-800">
                1. Material Photograph
              </span>
              <span className="font-mono text-[10px] text-sage-600">JPG / PNG / WEBP &le; 15MB</span>
            </div>
            <label
              className="group relative flex flex-col items-center justify-center min-h-[220px] border-2 border-dashed border-paper-300 hover:border-forest-700 bg-ivory-100 rounded-sm cursor-pointer overflow-hidden transition-colors"
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                handleFileChange(e.dataTransfer.files?.[0] || null);
              }}
            >
              <input
                type="file"
                accept=".jpg,.jpeg,.png,.webp"
                className="sr-only"
                onChange={(e) => handleFileChange(e.target.files?.[0] || null)}
              />
              {previewUrl ? (
                <>
                  <img
                    src={previewUrl}
                    alt="Specimen preview"
                    className="h-56 w-full object-cover"
                  />
                  <div className="absolute inset-x-0 bottom-0 bg-forest-950/80 text-ivory-50 px-3 py-2 flex items-center justify-between text-xs">
                    <span className="truncate font-mono">{file?.name}</span>
                    <span className="text-limepulse-300 shrink-0 ml-2">Replace</span>
                  </div>
                </>
              ) : (
                <div className="text-center p-6">
                  <div className="h-12 w-12 mx-auto rounded-sm bg-sage-100 border border-sage-200 flex items-center justify-center text-forest-700 mb-3 group-hover:scale-105 transition-transform">
                    <Upload className="h-5 w-5" />
                  </div>
                  <p className="text-sm font-medium text-forest-900">
                    Drop specimen image or click to browse
                  </p>
                  <p className="text-xs text-sage-600 mt-1">
                    Processed exclusively on local disk — never uploaded externally.
                  </p>
                </div>
              )}
            </label>
          </SectionCard>

          <SectionCard className="space-y-4">
            <span className="block font-mono text-[10px] uppercase tracking-[0.18em] text-forest-800">
              2. Quantity &amp; Weight
            </span>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Optional lot label (e.g. Bay 3 Copper Wire Intake)"
              className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
            />
            <div className="grid grid-cols-3 gap-3">
              <div className="col-span-2">
                <label className="block text-[11px] text-sage-600 mb-1">Gross Weight</label>
                <input
                  type="number"
                  step="0.01"
                  min="0.01"
                  required
                  value={weightValue}
                  onChange={(e) => setWeightValue(e.target.value)}
                  className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm font-mono"
                />
              </div>
              <div>
                <label className="block text-[11px] text-sage-600 mb-1">Unit</label>
                <select
                  value={weightUnit}
                  onChange={(e) => setWeightUnit(e.target.value as 'g' | 'kg' | 't')}
                  className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm font-mono"
                >
                  <option value="g">Grams (g)</option>
                  <option value="kg">Kilograms (kg)</option>
                  <option value="t">Tonnes (t)</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="block text-[11px] text-sage-600 mb-1">Packaging (kg)</label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={packagingWeightKg}
                  onChange={(e) => setPackagingWeightKg(e.target.value)}
                  className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm font-mono"
                />
              </div>
              <div>
                <label className="block text-[11px] text-sage-600 mb-1">Item Count</label>
                <input
                  type="number"
                  min="1"
                  value={itemCount}
                  onChange={(e) => setItemCount(e.target.value)}
                  className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm font-mono"
                />
              </div>
              <div>
                <label className="block text-[11px] text-sage-600 mb-1">Dimensions</label>
                <input
                  value={dimensionsText}
                  onChange={(e) => setDimensionsText(e.target.value)}
                  placeholder="60x40x40cm"
                  className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
                />
              </div>
            </div>

            <div className="flex items-center justify-between px-3 py-2 bg-sage-100 border border-sage-200 rounded-sm text-xs">
              <span className="flex items-center gap-1.5 text-forest-800">
                <Scale className="h-3.5 w-3.5" /> Auto-Converted Net Weight
              </span>
              <span className="font-mono font-semibold text-forest-900">
                {formatWeight(netWeightPreview)}
              </span>
            </div>
          </SectionCard>

          <SectionCard className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[10px] uppercase tracking-[0.18em] text-forest-800">
                3. Physical Quality Observations
              </span>
              <label className="inline-flex items-center gap-1.5 text-[11px] text-forest-800 cursor-pointer">
                <input
                  type="checkbox"
                  checked={measuredPhysically}
                  onChange={(e) => setMeasuredPhysically(e.target.checked)}
                />
                Physically Measured
              </label>
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs">
              {[
                ['Contamination (%)', contaminationPct, setContaminationPct],
                ['Dirt & Dust (%)', dirtDustLevel, setDirtDustLevel],
                ['Moisture Level (%)', moistureLevel, setMoistureLevel],
                ['Damage Level (%)', damageLevel, setDamageLevel],
                ['Est. Purity (%)', estimatedPurityPct, setEstimatedPurityPct],
              ].map(([lbl, val, setter]) => (
                <div key={lbl as string}>
                  <label className="block text-sage-600 mb-1">
                    {lbl as string}: <strong className="font-mono text-forest-900">{val as string}</strong>
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    value={val as string}
                    onChange={(e) => (setter as (v: string) => void)(e.target.value)}
                    className="w-full accent-forest-800"
                  />
                </div>
              ))}
              <div>
                <label className="block text-sage-600 mb-1">Surface Condition</label>
                <select
                  value={surfaceCondition}
                  onChange={(e) => setSurfaceCondition(e.target.value)}
                  className="w-full px-2.5 py-1.5 bg-ivory-100 border border-paper-300 rounded-sm"
                >
                  <option value="pristine">Pristine</option>
                  <option value="good">Good</option>
                  <option value="worn">Worn</option>
                  <option value="damaged">Damaged</option>
                  <option value="degraded">Degraded</option>
                </select>
              </div>
            </div>

            <div className="flex flex-wrap gap-4 text-xs text-forest-900 pt-1">
              <label className="inline-flex items-center gap-1.5 cursor-pointer">
                <input
                  type="checkbox"
                  checked={mixedMaterials}
                  onChange={(e) => setMixedMaterials(e.target.checked)}
                />
                Mixed materials visible
              </label>
              <label className="inline-flex items-center gap-1.5 cursor-pointer">
                <input
                  type="checkbox"
                  checked={reusableCondition}
                  onChange={(e) => setReusableCondition(e.target.checked)}
                />
                Reusable / intact item
              </label>
            </div>

            <div className="pt-3 border-t border-paper-200">
              <p className="text-[11px] text-sage-600 mb-2">
                Optional manual material override (leave blank for automatic CNN prediction):
              </p>
              <div className="grid grid-cols-2 gap-3">
                <select
                  value={overrideCategory}
                  onChange={(e) => {
                    setOverrideCategory(e.target.value);
                    setOverrideSubtype('');
                  }}
                  className="px-2.5 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-xs"
                >
                  <option value="">Auto-detect category</option>
                  {categories.map((c) => (
                    <option key={c.code} value={c.code}>
                      {c.name}
                    </option>
                  ))}
                </select>
                <select
                  value={overrideSubtype}
                  onChange={(e) => setOverrideSubtype(e.target.value)}
                  disabled={!selectedCatObj}
                  className="px-2.5 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-xs disabled:opacity-50"
                >
                  <option value="">Auto-suggest subtype</option>
                  {selectedCatObj?.subtypes.map((s) => (
                    <option key={s.code} value={s.code}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <textarea
              rows={2}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Inspector notes..."
              className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-xs"
            />
          </SectionCard>

          <Button
            type="submit"
            variant="copper"
            size="lg"
            loading={analyzing}
            icon={<ScanLine className="h-4 w-4" />}
            className="w-full"
          >
            {analyzing ? 'Running Local AI Pipeline...' : 'Run Classification & Valuation'}
          </Button>
        </form>

        {/* RIGHT PANEL: Real Pipeline Status & Results */}
        <div className="xl:col-span-7 space-y-5">
          {/* Pipeline Status Strip */}
          <SectionCard>
            <div className="flex items-center justify-between mb-3">
              <span className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-600">
                Backend Pipeline Telemetry
              </span>
              {result && (
                <span className="font-mono text-[10px] text-forest-700">
                  Completed in {result.total_processing_ms} ms
                </span>
              )}
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
              {PIPELINE_STAGES.map((stage, idx) => {
                const trace = result?.pipeline_trace?.[idx];
                const done = Boolean(result) || idx < activeStageIdx;
                const active = analyzing && idx === activeStageIdx;
                return (
                  <div
                    key={stage}
                    className={`p-2.5 rounded-sm border text-xs transition-colors ${
                      done
                        ? 'bg-sage-100 border-forest-600/40 text-forest-900'
                        : active
                        ? 'bg-limepulse-400/20 border-limepulse-500 text-forest-950'
                        : 'bg-ivory-100 border-paper-200 text-sage-400'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-1">
                      <span className="font-mono text-[9px] font-bold">0{idx + 1}</span>
                      {done ? (
                        <CheckCircle2 className="h-3.5 w-3.5 text-forest-700" />
                      ) : active ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin text-forest-800" />
                      ) : null}
                    </div>
                    <p className="mt-1 font-medium leading-tight text-[11px]">{stage}</p>
                    {trace && (
                      <p className="font-mono text-[9px] text-sage-600 mt-0.5">
                        {trace.duration_ms} ms
                      </p>
                    )}
                  </div>
                );
              })}
            </div>
          </SectionCard>

          {!result && !analyzing && (
            <SectionCard className="py-16 text-center">
              <div className="h-14 w-14 mx-auto rounded-sm bg-sage-100 border border-sage-200 flex items-center justify-center text-forest-700 mb-4">
                <FileImage className="h-6 w-6" />
              </div>
              <h3 className="font-display text-2xl text-forest-900">Awaiting Specimen</h3>
              <p className="text-sm text-sage-600 max-w-md mx-auto mt-2">
                Upload a recyclable material photograph and run the pipeline to inspect CNN class
                probabilities, quality score breakdown, regression valuation formula, and recovery
                recommendations.
              </p>
            </SectionCard>
          )}

          {result && (
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-5"
            >
              {/* Main Valuation Banner */}
              <div className="bg-forest-900 text-ivory-50 p-6 rounded-sm border border-forest-700 shadow-lab">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-2 mb-2">
                      <Badge variant="lime">{result.reference_code}</Badge>
                      <span
                        className={`px-2 py-0.5 text-[10px] font-mono uppercase rounded-sm border ${gradeColorClasses(
                          result.quality.quality_grade
                        )}`}
                      >
                        {result.quality.quality_grade} ({result.quality.overall_score}/100)
                      </span>
                    </div>
                    <h2 className="font-display text-3xl font-semibold">{result.subtype_name}</h2>
                    <p className="text-xs text-sage-200 mt-1">
                      {result.category_name} &bull; CNN Confidence:{' '}
                      <strong className="text-limepulse-300 font-mono">
                        {formatPercent(result.classification_confidence * 100)}
                      </strong>{' '}
                      ({result.confidence_band})
                    </p>
                  </div>
                  <div className="text-left sm:text-right">
                    <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-300">
                      Est. Net Recovery Value
                    </p>
                    <p className="font-display text-4xl font-semibold text-limepulse-300 mt-0.5">
                      {formatCurrency(result.valuation.estimated_net_recovery_value, result.currency)}
                    </p>
                    <p className="font-mono text-[10px] text-sage-200 mt-1">
                      Range: {formatCurrency(result.valuation.confidence_range_low)} &ndash;{' '}
                      {formatCurrency(result.valuation.confidence_range_high)}
                    </p>
                  </div>
                </div>

                {result.uncertainty_warning && result.uncertainty_message && (
                  <div className="mt-4 p-3 bg-copper-500/20 border border-copper-400/40 rounded-sm flex items-start gap-2.5 text-xs text-ivory-100">
                    <AlertTriangle className="h-4 w-4 text-copper-400 shrink-0 mt-0.5" />
                    <span>{result.uncertainty_message}</span>
                  </div>
                )}

                <div className="mt-5 pt-4 border-t border-forest-700 flex flex-wrap gap-3">
                  <Button
                    variant="copper"
                    size="sm"
                    icon={<Download className="h-3.5 w-3.5" />}
                    onClick={() =>
                      downloadAuthenticatedFile(
                        `/reports/assessments/${result.id}/pdf/`,
                        `RecycLens-${result.reference_code}.pdf`
                      )
                    }
                  >
                    Download PDF Report
                  </Button>
                  <Link
                    to={`/assessments/${result.id}`}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-forest-800 hover:bg-forest-700 border border-forest-600 rounded-sm"
                  >
                    Open Full Audit Record &rarr;
                  </Link>
                </div>
              </div>

              {/* Transparent Formula Breakdown */}
              <SectionCard>
                <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-copper-500 mb-2">
                  Transparent Valuation Ledger
                </p>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-4">
                  <div className="p-3 bg-ivory-200 rounded-sm">
                    <p className="text-[10px] font-mono text-sage-600">Recoverable Weight</p>
                    <p className="font-mono text-sm font-bold text-forest-900 mt-1">
                      {formatWeight(result.valuation.recoverable_weight_kg)}
                    </p>
                  </div>
                  <div className="p-3 bg-ivory-200 rounded-sm">
                    <p className="text-[10px] font-mono text-sage-600">Quality-Adj Rate</p>
                    <p className="font-mono text-sm font-bold text-forest-900 mt-1">
                      ${Number(result.valuation.quality_adjusted_rate_per_kg).toFixed(4)}/kg
                    </p>
                  </div>
                  <div className="p-3 bg-ivory-200 rounded-sm">
                    <p className="text-[10px] font-mono text-sage-600">Gross Value</p>
                    <p className="font-mono text-sm font-bold text-forest-900 mt-1">
                      {formatCurrency(result.valuation.gross_material_value)}
                    </p>
                  </div>
                  <div className="p-3 bg-ivory-200 rounded-sm">
                    <p className="text-[10px] font-mono text-sage-600">Processing Cost</p>
                    <p className="font-mono text-sm font-bold text-copper-600 mt-1">
                      -{formatCurrency(result.valuation.processing_cost)}
                    </p>
                  </div>
                </div>
                <div className="text-xs font-mono bg-sage-100 border border-sage-200 p-3 rounded-sm space-y-1 text-forest-900">
                  <p>Gross: {result.valuation.formula_breakdown.gross_expression}</p>
                  <p>Net: {result.valuation.formula_breakdown.net_expression}</p>
                  <p className="text-sage-700">{result.valuation.formula_breakdown.ml_adjusted_note}</p>
                </div>
                <p className="text-[11px] text-sage-600 mt-2.5 flex items-start gap-1.5">
                  <Info className="h-3.5 w-3.5 shrink-0 mt-0.5" />
                  <span>{result.valuation.disclaimer}</span>
                </p>
              </SectionCard>

              {/* Class Probabilities + Recommendation */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <SectionCard>
                  <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-600 mb-3">
                    CNN Ensemble Probabilities
                  </p>
                  <div className="space-y-2.5">
                    {Object.entries(result.class_probabilities).map(([cls, prob]) => (
                      <div key={cls}>
                        <div className="flex justify-between text-xs mb-1">
                          <span className="capitalize font-medium text-forest-900">
                            {cls.replace(/_/g, ' ')}
                          </span>
                          <span className="font-mono text-sage-700">
                            {(prob * 100).toFixed(1)}%
                          </span>
                        </div>
                        <div className="h-2 bg-ivory-200 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-forest-800 rounded-full transition-all"
                            style={{ width: `${Math.max(2, prob * 100)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </SectionCard>

                <SectionCard>
                  <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-copper-500 mb-1 flex items-center gap-1">
                    <Sparkles className="h-3.5 w-3.5" /> Recommended Recovery Pathway
                  </p>
                  <h3 className="font-display text-xl font-semibold text-forest-900">
                    {result.recommendation.method_label}
                  </h3>
                  <p className="text-xs text-charcoal-700 mt-2 leading-relaxed">
                    {result.recommendation.reason}
                  </p>
                  <div className="mt-3 flex gap-3 text-[11px] font-mono">
                    <span className="text-forest-800">
                      Recoverable: {result.recommendation.estimated_recoverable_pct}%
                    </span>
                    <span className="text-copper-600">
                      Est. Loss: {result.recommendation.estimated_material_loss_pct}%
                    </span>
                  </div>
                  {result.recommendation.quality_improvement_tips.length > 0 && (
                    <ul className="mt-3 pt-3 border-t border-paper-200 space-y-1 text-xs text-sage-700">
                      {result.recommendation.quality_improvement_tips.map((tip, i) => (
                        <li key={i}>&bull; {tip}</li>
                      ))}
                    </ul>
                  )}
                </SectionCard>
              </div>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
};
