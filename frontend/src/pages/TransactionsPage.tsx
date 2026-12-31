import React, { useEffect, useState } from 'react';
import { ArrowDownLeft, ArrowUpRight, Loader2, Plus } from 'lucide-react';
import { api, getApiErrorMessage } from '../services/api';
import { MaterialCategory, PaginatedResponse, TransactionRecord } from '../types';
import { Badge, Button, MetricTile, PageHeader, SectionCard } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { formatCurrency, formatDateTime, formatWeight } from '../utils/formatters';

export const TransactionsPage: React.FC = () => {
  const { hasRole } = useAuth();
  const toast = useToast();
  const [txs, setTxs] = useState<TransactionRecord[]>([]);
  const [categories, setCategories] = useState<MaterialCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);

  const [txType, setTxType] = useState<'purchase' | 'sale'>('purchase');
  const [subtypeId, setSubtypeId] = useState('');
  const [weightKg, setWeightKg] = useState('100');
  const [unitPrice, setUnitPrice] = useState('1.25');
  const [counterparty, setCounterparty] = useState('');
  const [saving, setSaving] = useState(false);

  const load = () => {
    setLoading(true);
    api
      .get<PaginatedResponse<TransactionRecord>>('/transactions/')
      .then((res) => setTxs(res.data.results))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
    api.get<MaterialCategory[]>('/materials/categories/').then((r) => {
      setCategories(r.data);
      const firstSub = r.data[0]?.subtypes[0];
      if (firstSub) setSubtypeId(firstSub.id);
    });
  }, []);

  const canCreate = hasRole(['super_admin', 'recycling_center_manager', 'scrap_dealer']);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.post('/transactions/', {
        tx_type: txType,
        subtype: subtypeId,
        weight_kg: Number(weightKg),
        unit_price_per_kg: Number(unitPrice),
        total_amount: Number((Number(weightKg) * Number(unitPrice)).toFixed(2)),
        counterparty_name: counterparty,
      });
      toast.push('success', 'Transaction Recorded', 'Ledger updated successfully.');
      setShowForm(false);
      setCounterparty('');
      load();
    } catch (err) {
      toast.push('error', 'Failed to save transaction', getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const sales = txs.filter((t) => t.tx_type === 'sale').reduce((s, t) => s + Number(t.total_amount), 0);
  const purchases = txs.filter((t) => t.tx_type === 'purchase').reduce((s, t) => s + Number(t.total_amount), 0);

  return (
    <div>
      <PageHeader
        eyebrow="Commercial Scrap Ledger"
        title="Purchase & Sales Transactions"
        description="Maintain auditable purchase intakes and buyer dispatches linked to local material subtypes."
        actions={
          canCreate && (
            <Button
              size="sm"
              icon={<Plus className="h-4 w-4" />}
              onClick={() => setShowForm((v) => !v)}
            >
              Record Transaction
            </Button>
          )
        }
      />

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
        <MetricTile label="Total Sales Revenue" value={formatCurrency(sales)} accent="lime" />
        <MetricTile label="Total Purchase Spend" value={formatCurrency(purchases)} accent="copper" />
        <MetricTile label="Net Operating Spread" value={formatCurrency(sales - purchases)} accent="forest" />
      </div>

      {showForm && (
        <SectionCard className="mb-6 bg-ivory-200/70 border-forest-600/40">
          <h3 className="font-display text-lg font-semibold text-forest-900 mb-3">
            New Commercial Record
          </h3>
          <form onSubmit={handleCreate} className="grid grid-cols-1 sm:grid-cols-5 gap-3 items-end">
            <select
              value={txType}
              onChange={(e) => setTxType(e.target.value as 'purchase' | 'sale')}
              className="px-3 py-2 bg-ivory-50 border border-paper-300 rounded-sm text-sm"
            >
              <option value="purchase">Purchase Intake</option>
              <option value="sale">Material Sale</option>
            </select>
            <select
              value={subtypeId}
              onChange={(e) => setSubtypeId(e.target.value)}
              className="px-3 py-2 bg-ivory-50 border border-paper-300 rounded-sm text-sm"
            >
              {categories.flatMap((c) =>
                c.subtypes.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name}
                  </option>
                ))
              )}
            </select>
            <input
              type="number"
              step="0.01"
              value={weightKg}
              onChange={(e) => setWeightKg(e.target.value)}
              placeholder="Weight (kg)"
              className="px-3 py-2 bg-ivory-50 border border-paper-300 rounded-sm text-sm font-mono"
            />
            <input
              type="number"
              step="0.01"
              value={unitPrice}
              onChange={(e) => setUnitPrice(e.target.value)}
              placeholder="$/kg"
              className="px-3 py-2 bg-ivory-50 border border-paper-300 rounded-sm text-sm font-mono"
            />
            <Button type="submit" loading={saving}>
              Save Record
            </Button>
            <input
              value={counterparty}
              onChange={(e) => setCounterparty(e.target.value)}
              placeholder="Supplier or buyer name"
              className="sm:col-span-5 px-3 py-2 bg-ivory-50 border border-paper-300 rounded-sm text-sm"
            />
          </form>
        </SectionCard>
      )}

      <SectionCard padded={false} className="overflow-x-auto">
        {loading ? (
          <div className="flex justify-center py-14">
            <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
          </div>
        ) : (
          <table className="w-full text-left text-sm border-collapse min-w-[780px]">
            <thead>
              <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
                <th className="py-3 px-4">Code</th>
                <th className="py-3 px-4">Type</th>
                <th className="py-3 px-4">Material</th>
                <th className="py-3 px-4">Counterparty</th>
                <th className="py-3 px-4">Weight</th>
                <th className="py-3 px-4">Rate</th>
                <th className="py-3 px-4 text-right">Total</th>
                <th className="py-3 px-4">Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-paper-200">
              {txs.map((t) => (
                <tr key={t.id} className="hover:bg-ivory-200/40">
                  <td className="py-3 px-4 font-mono text-xs font-semibold text-forest-900">
                    {t.tx_code}
                  </td>
                  <td className="py-3 px-4">
                    <Badge variant={t.tx_type === 'sale' ? 'lime' : 'copper'}>
                      {t.tx_type === 'sale' ? (
                        <ArrowUpRight className="h-3 w-3" />
                      ) : (
                        <ArrowDownLeft className="h-3 w-3" />
                      )}
                      {t.tx_type}
                    </Badge>
                  </td>
                  <td className="py-3 px-4">{t.subtype_name}</td>
                  <td className="py-3 px-4 text-xs text-charcoal-700">{t.counterparty_name || '—'}</td>
                  <td className="py-3 px-4 font-mono text-xs">{formatWeight(t.weight_kg)}</td>
                  <td className="py-3 px-4 font-mono text-xs">${t.unit_price_per_kg}/kg</td>
                  <td className="py-3 px-4 font-mono text-sm font-semibold text-right text-forest-900">
                    {formatCurrency(t.total_amount, t.currency)}
                  </td>
                  <td className="py-3 px-4 text-xs text-sage-600">{formatDateTime(t.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </SectionCard>
    </div>
  );
};
