import React from 'react';
import { CheckCircle2, Loader2 } from 'lucide-react';
import { PipelineStepTrace } from '../../types';

const LABELS = [
  'Image Uploaded',
  'OpenCV Preprocessing',
  'CNN Classification',
  'Quality Assessment',
  'Regression Valuation',
  'Saved to Database',
];

export const AnalysisPipelineTracker: React.FC<{
  traces?: PipelineStepTrace[];
  analyzing?: boolean;
  activeIndex?: number;
}> = ({ traces = [], analyzing = false, activeIndex = -1 }) => (
  <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2">
    {LABELS.map((label, idx) => {
      const trace = traces[idx];
      const done = Boolean(trace) || (!analyzing && traces.length > 0);
      const active = analyzing && idx === activeIndex;
      return (
        <div
          key={label}
          className={`p-2.5 rounded-sm border text-[11px] transition-colors ${
            done
              ? 'bg-sage-100 border-forest-600/40 text-forest-900'
              : active
              ? 'bg-limepulse-400/20 border-limepulse-500 text-forest-950'
              : 'bg-ivory-100 border-paper-200 text-sage-500'
          }`}
        >
          <div className="flex items-center justify-between">
            <span className="font-mono text-[9px] font-bold">0{idx + 1}</span>
            {done ? (
              <CheckCircle2 className="h-3.5 w-3.5 text-forest-700" />
            ) : active ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin text-forest-800" />
            ) : null}
          </div>
          <p className="mt-1 font-medium leading-tight">{trace?.label || label}</p>
          {trace && <p className="font-mono text-[9px] text-sage-600 mt-0.5">{trace.duration_ms} ms</p>}
        </div>
      );
    })}
  </div>
);
