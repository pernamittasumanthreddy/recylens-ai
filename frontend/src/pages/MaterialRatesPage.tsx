import React, { useEffect, useState } from 'react';
import { Loader2, Save } from 'lucide-react';
import { api, getApiErrorMessage } from '../services/api';
import { MaterialRate } from '../types';
import { Button, PageHeader, SectionCard } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { formatDateTime } from '../utils/formatters';

export const MaterialRatesPage: React.FC = () => {
  const { hasRole } = useAuth();
  const toast = useToast();
  const [rates, setRates] = useState<MaterialRate[]>([]);
  const [drafts, setDrafts] = useState<Record<string, { rate: string; proc: string }>>({});
  const [loading, setLoading] = useState(true);
  const [savingId, setSavingId] = useState<string | null>(null);

  const isAdmin = hasRole(['super_admin']);

  const load = () => {
    setLoading(true);
    api
      .get<MaterialRate[]>('/materials/rates/')
      .then((res) => {
        setRates(res.data);
        const map: Record<string, { rate: string; proc: string }> = {};
        res.data.forEach((r) => {
          map[r.id] = { rate: String(r.rate_per_kg), proc: String(r.processing_cost_per_kg) };
        });
        setDrafts(map);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const saveRate = async (id: string) => {
    const d = drafts[id];
    if (!d) return;
    setSavingId(id);
    try {
      await api.patch(`/materials/rates/${id}/`, {
        rate_per_kg: d.rate,
        processing_cost_per_kg: d.proc,
        reason: 'Manual local rate adjustment via Console',
      });
      toast.push('success', 'Rate Updated', 'Historical rate log recorded.');
      load();
    } catch (err) {
      toast.push('error', 'Update failed', getApiErrorMessage(err));
    } finally {
      setSavingId(null);
    }
  };

  return (
    <div>
      <PageHeader
        eyebrow="Local Pricing Governance"
        title="Material Rate Registry"
        description="Administrator-maintained baseline rates stored locally in the database. Zero external market price APIs are used."
      />

      <SectionCard padded={false} className="overflow-x-auto">
        {loading ? (
          <div className="flex justify-center py-16">
            <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
          </div>
        ) : (
          <table className="w-full text-left text-sm border-collapse min-w-[820px]">
            <thead>
              <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
                <th className="py-3 px-4">Category / Subtype</th>
                <th className="py-3 px-4">Rate (USD/kg)</th>
                <th className="py-3 px-4">Processing Cost (USD/kg)</th>
                <th className="py-3 px-4">Source Label</th>
                <th className="py-3 px-4">Last Updated</th>
                {isAdmin && <th className="py-3 px-4 text-right">Action</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-paper-200">
              {rates.map((r) => (
                <tr key={r.id} className="hover:bg-ivory-200/40">
                  <td className="py-2.5 px-4">
                    <p className="font-medium text-forest-900">{r.subtype_name}</p>
                    <p className="text-xs text-sage-600">{r.category_name}</p>
                  </td>
                  <td className="py-2.5 px-4">
                    {isAdmin ? (
                      <input
                        type="number"
                        step="0.01"
                        value={drafts[r.id]?.rate ?? r.rate_per_kg}
                        onChange={(e) =>
                          setDrafts((p) => ({
                            ...p,
                            [r.id]: { ...p[r.id], rate: e.target.value },
                          }))
                        }
                        className="w-24 px-2 py-1 bg-ivory-50 border border-paper-300 rounded-sm font-mono text-xs"
                      />
                    ) : (
                      <span className="font-mono text-xs">${r.rate_per_kg}</span>
                    )}
                  </td>
                  <td className="py-2.5 px-4">
                    {isAdmin ? (
                      <input
                        type="number"
                        step="0.01"
                        value={drafts[r.id]?.proc ?? r.processing_cost_per_kg}
                        onChange={(e) =>
                          setDrafts((p) => ({
                            ...p,
                            [r.id]: { ...p[r.id], proc: e.target.value },
                          }))
                        }
                        className="w-24 px-2 py-1 bg-ivory-50 border border-paper-300 rounded-sm font-mono text-xs"
                      />
                    ) : (
                      <span className="font-mono text-xs">${r.processing_cost_per_kg}</span>
                    )}
                  </td>
                  <td className="py-2.5 px-4 text-xs text-sage-700">{r.source_label}</td>
                  <td className="py-2.5 px-4 text-xs text-sage-600">
                    {formatDateTime(r.updated_at)}
                    {r.updated_by_name && <span className="block">{r.updated_by_name}</span>}
                  </td>
                  {isAdmin && (
                    <td className="py-2.5 px-4 text-right">
                      <Button
                        size="sm"
                        variant="outline"
                        loading={savingId === r.id}
                        icon={<Save className="h-3.5 w-3.5" />}
                        onClick={() => saveRate(r.id)}
                      >
                        Save
                      </Button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </SectionCard>
    </div>
  );
};
