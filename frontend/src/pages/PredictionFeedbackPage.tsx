import React, { useEffect, useState } from 'react';
import { ArrowRight, Loader2, MessageSquareText } from 'lucide-react';
import { PredictionFeedbackItem, mlService } from '../services/mlService';
import { Badge, EmptyState, PageHeader, SectionCard } from '../components/ui';
import { formatDateTime } from '../utils/formatters';

export const PredictionFeedbackPage: React.FC = () => {
  const [items, setItems] = useState<PredictionFeedbackItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    mlService.listFeedback().then(setItems).finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <PageHeader
        eyebrow="Human-in-the-Loop Evaluation"
        title="Prediction Feedback Queue"
        description="Audit manual corrections submitted by inspectors to diagnose CNN confusion pairs before the next local retrain."
      />

      {loading ? (
        <div className="flex justify-center py-16">
          <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          icon={<MessageSquareText className="h-5 w-5" />}
          title="No Corrections Logged Yet"
          description="When an inspector overrides a CNN prediction on an assessment detail page, the correction appears here for evaluation."
        />
      ) : (
        <SectionCard padded={false} className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse min-w-[740px]">
            <thead>
              <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
                <th className="py-3 px-4">Reference</th>
                <th className="py-3 px-4">Correction</th>
                <th className="py-3 px-4">Model Conf.</th>
                <th className="py-3 px-4">Submitted By</th>
                <th className="py-3 px-4">Comment</th>
                <th className="py-3 px-4">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-paper-200">
              {items.map((fb) => (
                <tr key={fb.id}>
                  <td className="py-3 px-4 font-mono font-semibold text-forest-900">
                    {fb.assessment_reference}
                  </td>
                  <td className="py-3 px-4">
                    <span className="inline-flex items-center gap-1.5 font-mono">
                      <Badge variant="copper">{fb.predicted_category}</Badge>
                      <ArrowRight className="h-3 w-3 text-sage-500" />
                      <Badge variant="lime">{fb.corrected_subtype || fb.corrected_category}</Badge>
                    </span>
                  </td>
                  <td className="py-3 px-4 font-mono">{(fb.predicted_confidence * 100).toFixed(1)}%</td>
                  <td className="py-3 px-4">{fb.submitted_by_name || 'Inspector'}</td>
                  <td className="py-3 px-4 text-sage-700">{fb.comment || '—'}</td>
                  <td className="py-3 px-4 font-mono text-sage-600">{formatDateTime(fb.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </SectionCard>
      )}
    </div>
  );
};
