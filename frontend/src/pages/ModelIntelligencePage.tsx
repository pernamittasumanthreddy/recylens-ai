import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Cpu, Loader2, Play, ShieldAlert } from 'lucide-react';
import { api, getApiErrorMessage } from '../services/api';
import { ModelIntelligenceOverview } from '../types';
import { Badge, Button, MetricTile, PageHeader, SectionCard } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';

export const ModelIntelligencePage: React.FC = () => {
  const { hasRole } = useAuth();
  const toast = useToast();
  const [data, setData] = useState<ModelIntelligenceOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [trainingTask, setTrainingTask] = useState<string | null>(null);

  const load = () => {
    setLoading(true);
    api
      .get<ModelIntelligenceOverview>('/ml/overview/')
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const triggerTraining = async (task: 'classification' | 'regression') => {
    setTrainingTask(task);
    try {
      await api.post('/ml/train/', { task, epochs: 12, cv_folds: 5 });
      toast.push('success', 'Model Trained Locally', `Updated active ${task} model artifact.`);
      load();
    } catch (err) {
      toast.push('error', 'Training failed', getApiErrorMessage(err));
    } finally {
      setTrainingTask(null);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
      </div>
    );
  }
  if (!data) return null;

  const cls = data.classification.active_model;
  const reg = data.regression.active_model;
  const isAdmin = hasRole(['super_admin']);

  const epochSeries =
    cls?.metrics.training_history.train_loss.map((loss, i) => ({
      epoch: i + 1,
      train_loss: loss,
      val_loss: cls.metrics.training_history.val_loss[i] ?? null,
      train_acc: (cls.metrics.training_history.train_accuracy[i] ?? 0) * 100,
      val_acc: (cls.metrics.training_history.val_accuracy[i] ?? 0) * 100,
    })) || [];

  return (
    <div>
      <PageHeader
        eyebrow="Local ML Registry & Evaluation"
        title="Model Intelligence Laboratory"
        description="Transparent metrics, confusion matrix, training curves, and 5-algorithm regression comparison executed strictly on local hardware."
        actions={
          isAdmin && (
            <>
              <Button
                variant="outline"
                size="sm"
                loading={trainingTask === 'classification'}
                icon={<Play className="h-3.5 w-3.5" />}
                onClick={() => triggerTraining('classification')}
              >
                Retrain CNN Hybrid
              </Button>
              <Button
                variant="primary"
                size="sm"
                loading={trainingTask === 'regression'}
                icon={<Play className="h-3.5 w-3.5" />}
                onClick={() => triggerTraining('regression')}
              >
                Retrain Regressors
              </Button>
            </>
          )
        }
      />

      {(cls?.is_development_data || reg?.is_development_data) && (
        <div className="mb-6 p-4 bg-copper-500/15 border border-copper-500/40 rounded-sm flex items-start gap-3 text-sm text-forest-950">
          <ShieldAlert className="h-5 w-5 text-copper-600 shrink-0 mt-0.5" />
          <div>
            <p className="font-semibold">Development Training Data Disclosure</p>
            <p className="text-xs text-charcoal-700 mt-1">
              Active models were trained locally on clearly labelled synthetic development datasets to
              verify the complete CNN and regression pipeline offline. Import real labelled facility
              photographs in Datasets before relying on metrics for production grading.
            </p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
        <MetricTile
          label="Classifier Accuracy"
          value={cls ? `${(cls.metrics.accuracy * 100).toFixed(2)}%` : 'Untrained'}
          sublabel={cls ? `CNN-only: ${(cls.metrics.cnn_only_accuracy * 100).toFixed(1)}%` : undefined}
          accent="forest"
          icon={<Cpu className="h-4 w-4 text-forest-700" />}
        />
        <MetricTile
          label="Macro F1 Score"
          value={cls ? `${(cls.metrics.f1_macro * 100).toFixed(2)}%` : '—'}
          sublabel={cls?.version || 'No model'}
          accent="lime"
        />
        <MetricTile
          label="Selected Regressor R²"
          value={reg ? reg.metrics.best_metrics.r2_score.toFixed(4) : '—'}
          sublabel={reg?.metrics.selected_name || 'Formula fallback'}
          accent="copper"
        />
        <MetricTile
          label="Human Corrections"
          value={String(data.feedback_corrections_count)}
          sublabel="Logged feedback entries"
          accent="neutral"
        />
      </div>

      {/* Regression Comparison Table */}
      {reg && (
        <SectionCard className="mb-6">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
            <div>
              <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-copper-500">
                5-Fold Cross-Validation Benchmark ({reg.version})
              </p>
              <h2 className="font-display text-xl font-semibold text-forest-900">
                Regression Algorithm Comparison
              </h2>
            </div>
            <Badge variant="lime">Winner: {reg.metrics.selected_name}</Badge>
          </div>
          <p className="text-xs text-sage-700 mb-4 bg-sage-100 border border-sage-200 p-3 rounded-sm">
            {reg.metrics.selection_explanation}
          </p>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-center">
            <div className="lg:col-span-7 overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
                    <th className="py-2.5 px-3">Algorithm</th>
                    <th className="py-2.5 px-3">Test R²</th>
                    <th className="py-2.5 px-3">CV R² Mean</th>
                    <th className="py-2.5 px-3">MAE</th>
                    <th className="py-2.5 px-3">RMSE</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-paper-200 font-mono">
                  {reg.metrics.comparison.map((row) => (
                    <tr
                      key={row.key}
                      className={row.key === reg.metrics.selected_key ? 'bg-limepulse-400/15 font-semibold' : ''}
                    >
                      <td className="py-2.5 px-3 font-sans text-forest-900">{row.name}</td>
                      <td className="py-2.5 px-3">{row.r2_score.toFixed(4)}</td>
                      <td className="py-2.5 px-3">
                        {row.cv_r2_mean.toFixed(4)} ± {row.cv_r2_std.toFixed(4)}
                      </td>
                      <td className="py-2.5 px-3">${row.mae.toFixed(2)}</td>
                      <td className="py-2.5 px-3">${row.rmse.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="lg:col-span-5 h-52">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={reg.metrics.comparison}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#DFD6C0" />
                  <XAxis dataKey="key" tick={{ fontSize: 9, fill: '#5D7061' }} />
                  <YAxis tick={{ fontSize: 10, fill: '#5D7061' }} />
                  <Tooltip />
                  <Bar dataKey="rmse" name="RMSE ($)" fill="#B8734A" radius={[2, 2, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </SectionCard>
      )}

      {/* CNN Training Curve & Confusion Matrix */}
      {cls && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
          <SectionCard className="lg:col-span-6">
            <h3 className="font-display text-lg font-semibold text-forest-900 mb-3">
              NumPy CNN Loss &amp; Accuracy Curve
            </h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={epochSeries}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#DFD6C0" />
                  <XAxis dataKey="epoch" tick={{ fontSize: 10 }} />
                  <YAxis tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Line type="monotone" dataKey="train_loss" stroke="#173127" strokeWidth={2} name="Train Loss" dot={false} />
                  <Line type="monotone" dataKey="val_loss" stroke="#B8734A" strokeWidth={2} name="Val Loss" dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </SectionCard>

          <SectionCard className="lg:col-span-6 overflow-x-auto">
            <h3 className="font-display text-lg font-semibold text-forest-900 mb-3">
              Held-Out Confusion Matrix ({cls.metrics.held_out_test_count} Samples)
            </h3>
            <table className="w-full text-[11px] font-mono border-collapse">
              <thead>
                <tr>
                  <th className="p-1.5 text-left text-sage-600">True \ Pred</th>
                  {cls.metrics.class_names.map((c) => (
                    <th key={c} className="p-1.5 text-center text-sage-700">
                      {c.slice(0, 4)}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {cls.metrics.confusion_matrix.map((row, ri) => (
                  <tr key={ri}>
                    <td className="p-1.5 font-medium text-forest-900">
                      {cls.metrics.class_names[ri].slice(0, 8)}
                    </td>
                    {row.map((val, ci) => (
                      <td
                        key={ci}
                        className={`p-1.5 text-center border border-paper-200 ${
                          ri === ci && val > 0
                            ? 'bg-forest-800 text-limepulse-300 font-bold'
                            : val > 0
                            ? 'bg-copper-500/20 text-copper-600'
                            : 'bg-ivory-100 text-sage-400'
                        }`}
                      >
                        {val}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </SectionCard>
        </div>
      )}
    </div>
  );
};
