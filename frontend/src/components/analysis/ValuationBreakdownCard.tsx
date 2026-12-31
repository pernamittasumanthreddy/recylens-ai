import React from 'react';
import { Info } from 'lucide-react';
import { SectionCard } from '../ui';
import { formatCurrency, formatWeight } from '../../utils/formatters';

interface BreakdownProps {
  currency: string;
  recoverableWeightKg: number | string;
  materialLossKg: number | string;
  baseRate: number | string;
  qualityMultiplier: number | string;
  adjustedRate: number | string;
  grossValue: number | string;
  processingCost: number | string;
  netValue: number | string;
  rangeLow: number | string;
  rangeHigh: number | string;
  disclaimer?: string;
}

export const ValuationBreakdownCard: React.FC<BreakdownProps> = ({
  currency,
  recoverableWeightKg,
  materialLossKg,
  baseRate,
  qualityMultiplier,
  adjustedRate,
  grossValue,
  processingCost,
  netValue,
  rangeLow,
  rangeHigh,
  disclaimer,
}) => (
  <SectionCard>
    <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-copper-500 mb-3">
      Transparent Valuation Equation
    </p>
    <div className="divide-y divide-paper-200 text-xs">
      {[
        ['Recoverable Weight', formatWeight(recoverableWeightKg)],
        ['Material Loss', formatWeight(materialLossKg)],
        ['Base Local Rate', `$${Number(baseRate).toFixed(4)} / kg`],
        ['Quality Multiplier', `${Number(qualityMultiplier).toFixed(2)}×`],
        ['Quality-Adjusted Rate', `$${Number(adjustedRate).toFixed(4)} / kg`],
        ['Gross Material Value', formatCurrency(grossValue, currency)],
        ['Processing Cost Deduction', `− ${formatCurrency(processingCost, currency)}`],
      ].map(([label, val]) => (
        <div key={label} className="flex justify-between py-2">
          <span className="text-sage-700">{label}</span>
          <span className="font-mono font-medium text-forest-900">{val}</span>
        </div>
      ))}
      <div className="flex justify-between pt-3 text-sm font-semibold text-forest-900">
        <span>Estimated Net Recovery Value</span>
        <span className="font-mono">{formatCurrency(netValue, currency)}</span>
      </div>
    </div>
    <p className="font-mono text-[10px] text-sage-600 mt-2">
      Model uncertainty range: {formatCurrency(rangeLow, currency)} &ndash; {formatCurrency(rangeHigh, currency)}
    </p>
    {disclaimer && (
      <p className="mt-3 pt-3 border-t border-paper-200 text-[11px] text-sage-600 flex items-start gap-1.5">
        <Info className="h-3.5 w-3.5 shrink-0 mt-0.5" />
        <span>{disclaimer}</span>
      </p>
    )}
  </SectionCard>
);
