import React from 'react';
import { Info } from 'lucide-react';
import { SectionCard } from '../ui';
import { gradeColorClasses } from '../../utils/formatters';

interface QualityMeterProps {
  overallScore: string | number;
  grade: string;
  contaminationPct: string | number;
  dirtLevel: string | number;
  moistureLevel: string | number;
  damageLevel: string | number;
  purityPct: string | number;
  measuredPhysically: boolean;
  notice?: string;
}

export const QualityMeterPanel: React.FC<QualityMeterProps> = ({
  overallScore,
  grade,
  contaminationPct,
  dirtLevel,
  moistureLevel,
  damageLevel,
  purityPct,
  measuredPhysically,
  notice,
}) => {
  const rows = [
    { label: 'Est. Purity', value: Number(purityPct), bar: 'bg-forest-700' },
    { label: 'Contamination', value: Number(contaminationPct), bar: 'bg-copper-500' },
    { label: 'Dirt & Dust', value: Number(dirtLevel), bar: 'bg-copper-400' },
    { label: 'Moisture', value: Number(moistureLevel), bar: 'bg-sage-600' },
    { label: 'Surface Damage', value: Number(damageLevel), bar: 'bg-red-800/75' },
  ];

  return (
    <SectionCard className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-600">
            {measuredPhysically ? 'Physically Measured Grading' : 'Visual Screening + User Input'}
          </p>
          <p className="font-display text-2xl font-semibold text-forest-900 mt-0.5">
            {overallScore} <span className="text-sm text-sage-500">/ 100</span>
          </p>
        </div>
        <span
          className={`px-2.5 py-1 text-[10px] font-mono uppercase rounded-sm border ${gradeColorClasses(grade)}`}
        >
          {grade}
        </span>
      </div>

      <div className="space-y-2.5">
        {rows.map((row) => (
          <div key={row.label}>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-charcoal-700">{row.label}</span>
              <span className="font-mono text-forest-900">{row.value.toFixed(0)}%</span>
            </div>
            <div className="h-2 bg-ivory-200 rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full ${row.bar}`}
                style={{ width: `${Math.max(2, Math.min(100, row.value))}%` }}
              />
            </div>
          </div>
        ))}
      </div>

      {notice && (
        <p className="text-[11px] text-sage-600 pt-2 border-t border-paper-200 flex items-start gap-1.5">
          <Info className="h-3.5 w-3.5 shrink-0 mt-0.5" />
          <span>{notice}</span>
        </p>
      )}
    </SectionCard>
  );
};
