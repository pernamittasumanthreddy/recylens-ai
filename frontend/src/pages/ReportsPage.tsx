import React, { useEffect, useState } from 'react';
import { Download, FileSpreadsheet, FileText, Loader2 } from 'lucide-react';
import { api, downloadAuthenticatedFile } from '../services/api';
import { AssessmentListItem, PaginatedResponse } from '../types';
import { Button, PageHeader, SectionCard } from '../components/ui';
import { formatCurrency, formatDateTime, formatWeight } from '../utils/formatters';

export const ReportsPage: React.FC = () => {
  const [items, setItems] = useState<AssessmentListItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<PaginatedResponse<AssessmentListItem>>('/valuation/assessments/', { params: { page_size: 25 } })
      .then((res) => setItems(res.data.results))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <PageHeader
        eyebrow="Local Export & Download Center"
        title="Valuation Reports"
        description="Generate polished PDF assessment certificates, CSV datasets, and styled Excel workbooks locally with zero external reporting services."
      />

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mb-6">
        <SectionCard className="flex items-start justify-between gap-4">
          <div>
            <div className="h-10 w-10 rounded-sm bg-sage-100 border border-sage-200 flex items-center justify-center text-forest-800 mb-3">
              <FileText className="h-5 w-5" />
            </div>
            <h2 className="font-display text-xl font-semibold text-forest-900">Complete CSV Export</h2>
            <p className="text-xs text-sage-600 mt-1">
              Raw assessment archive including weights, rates, scores, and model versions.
            </p>
          </div>
          <Button
            size="sm"
            variant="outline"
            icon={<Download className="h-3.5 w-3.5" />}
            onClick={() => downloadAuthenticatedFile('/reports/export/csv/', 'RecycLens-Assessments.csv')}
          >
            CSV
          </Button>
        </SectionCard>

        <SectionCard className="flex items-start justify-between gap-4">
          <div>
            <div className="h-10 w-10 rounded-sm bg-copper-500/15 border border-copper-500/30 flex items-center justify-center text-copper-600 mb-3">
              <FileSpreadsheet className="h-5 w-5" />
            </div>
            <h2 className="font-display text-xl font-semibold text-forest-900">Excel Workbook (.xlsx)</h2>
            <p className="text-xs text-sage-600 mt-1">
              Styled OpenPyXL spreadsheet prepared for recycling audits and financial reconciliation.
            </p>
          </div>
          <Button
            size="sm"
            variant="copper"
            icon={<Download className="h-3.5 w-3.5" />}
            onClick={() => downloadAuthenticatedFile('/reports/export/excel/', 'RecycLens-Assessments.xlsx')}
          >
            Excel
          </Button>
        </SectionCard>
      </div>

      <SectionCard padded={false} className="overflow-x-auto">
        <div className="px-6 py-4 border-b border-paper-200">
          <h2 className="font-display text-lg font-semibold text-forest-900">
            Individual Assessment PDF Reports
          </h2>
        </div>
        {loading ? (
          <div className="flex justify-center py-14">
            <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
          </div>
        ) : (
          <table className="w-full text-left text-sm border-collapse min-w-[680px]">
            <thead>
              <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
                <th className="py-2.5 px-4">Reference</th>
                <th className="py-2.5 px-4">Material</th>
                <th className="py-2.5 px-4">Weight</th>
                <th className="py-2.5 px-4">Net Value</th>
                <th className="py-2.5 px-4">Date</th>
                <th className="py-2.5 px-4 text-right">PDF Report</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-paper-200">
              {items.map((item) => (
                <tr key={item.id}>
                  <td className="py-3 px-4 font-mono text-xs font-semibold text-forest-900">
                    {item.reference_code}
                  </td>
                  <td className="py-3 px-4">{item.subtype_name}</td>
                  <td className="py-3 px-4 font-mono text-xs">{formatWeight(item.net_weight_kg)}</td>
                  <td className="py-3 px-4 font-mono text-xs font-semibold">
                    {formatCurrency(item.estimated_net_value, item.currency)}
                  </td>
                  <td className="py-3 px-4 text-xs text-sage-600">{formatDateTime(item.created_at)}</td>
                  <td className="py-3 px-4 text-right">
                    <Button
                      size="sm"
                      variant="outline"
                      icon={<Download className="h-3.5 w-3.5" />}
                      onClick={() =>
                        downloadAuthenticatedFile(
                          `/reports/assessments/${item.id}/pdf/`,
                          `RecycLens-${item.reference_code}.pdf`
                        )
                      }
                    >
                      PDF
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </SectionCard>
    </div>
  );
};
