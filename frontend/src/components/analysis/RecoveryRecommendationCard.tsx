import React from 'react';
import { AlertTriangle, CheckCircle2, Recycle, ShieldAlert } from 'lucide-react';
import { Badge, SectionCard } from '../ui';

interface RecommendationProps {
  methodLabel: string;
  priority: string;
  reason: string;
  recoverablePct: string | number;
  lossPct: string | number;
  tips: string[];
  safetyNotes?: string;
  downstream?: string[];
}

export const RecoveryRecommendationCard: React.FC<RecommendationProps> = ({
  methodLabel,
  priority,
  reason,
  recoverablePct,
  lossPct,
  tips,
  safetyNotes,
  downstream = [],
}) => {
  const badgeVariant = priority === 'caution' ? 'copper' : priority === 'high' ? 'lime' : 'sage';
  return (
    <SectionCard className="space-y-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-copper-500 flex items-center gap-1.5">
            <Recycle className="h-3.5 w-3.5" /> Recommended Recovery Pathway
          </p>
          <h3 className="font-display text-xl font-semibold text-forest-900 mt-1">{methodLabel}</h3>
        </div>
        <Badge variant={badgeVariant}>{priority} priority</Badge>
      </div>

      <p className="text-sm text-charcoal-700 leading-relaxed">{reason}</p>

      <div className="grid grid-cols-2 gap-3 text-xs font-mono">
        <div className="p-2.5 bg-sage-100 border border-sage-200 rounded-sm">
          <span className="text-sage-700 block text-[10px]">Recoverable Yield</span>
          <strong className="text-forest-900 text-sm">{recoverablePct}%</strong>
        </div>
        <div className="p-2.5 bg-ivory-200 border border-paper-300 rounded-sm">
          <span className="text-sage-700 block text-[10px]">Est. Material Loss</span>
          <strong className="text-copper-600 text-sm">{lossPct}%</strong>
        </div>
      </div>

      {safetyNotes && (
        <div className="p-3 bg-copper-500/15 border border-copper-500/35 rounded-sm flex items-start gap-2 text-xs text-forest-950">
          {priority === 'caution' ? (
            <ShieldAlert className="h-4 w-4 text-copper-600 shrink-0 mt-0.5" />
          ) : (
            <AlertTriangle className="h-4 w-4 text-copper-600 shrink-0 mt-0.5" />
          )}
          <span>{safetyNotes}</span>
        </div>
      )}

      {tips.length > 0 && (
        <ul className="space-y-1.5 pt-2 border-t border-paper-200 text-xs text-forest-900">
          {tips.map((t, i) => (
            <li key={i} className="flex items-start gap-2">
              <CheckCircle2 className="h-3.5 w-3.5 text-forest-700 shrink-0 mt-0.5" />
              <span>{t}</span>
            </li>
          ))}
        </ul>
      )}

      {downstream.length > 0 && (
        <div className="flex flex-wrap gap-1.5 pt-1">
          {downstream.map((d) => (
            <Badge key={d} variant="ivory">{d}</Badge>
          ))}
        </div>
      )}
    </SectionCard>
  );
};
