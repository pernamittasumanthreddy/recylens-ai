import React, { useEffect, useState } from 'react';
import { Loader2 } from 'lucide-react';
import { RateHistoryRecord, materialsService } from '../../services/materialsService';
import { formatDateTime } from '../../utils/formatters';

export const RateHistoryPanel: React.FC<{ rateId: string }> = ({ rateId }) => {
  const [rows, setRows] = useState<RateHistoryRecord[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    materialsService.getRateHistory(rateId).then(setRows).finally(() => setLoading(false));
  }, [rateId]);

  if (loading) {
    return (
      <div className="flex justify-center py-8">
        <Loader2 className="h-5 w-5 animate-spin text-forest-800" />
      </div>
    );
  }
  if (!rows.length) {
    return <p className="text-xs text-sage-600 py-4">No historical revisions recorded yet.</p>;
  }
  return (
    <div className="divide-y divide-paper-200 text-xs">
      {rows.map((r) => (
        <div key={r.id} className="py-2.5 flex items-center justify-between gap-4">
          <div>
            <p className="font-mono text-forest-900 font-semibold">
              {r.previous_rate_per_kg ? `$${r.previous_rate_per_kg}` : 'Seed'} &rarr; ${r.new_rate_per_kg}/kg
            </p>
            <p className="text-sage-600 mt-0.5">{r.reason}</p>
          </div>
          <div className="text-right font-mono text-[10px] text-sage-600 shrink-0">
            <p>{r.changed_by_name}</p>
            <p>{formatDateTime(r.created_at)}</p>
          </div>
        </div>
      ))}
    </div>
  );
};
