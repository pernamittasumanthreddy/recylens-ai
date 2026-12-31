import React, { useEffect, useState } from 'react';
import { Loader2, Shield } from 'lucide-react';
import { api } from '../services/api';
import { AuditLogItem, PaginatedResponse } from '../types';
import { Badge, PageHeader, SectionCard } from '../components/ui';
import { formatDateTime } from '../utils/formatters';

export const AuditLogsPage: React.FC = () => {
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<PaginatedResponse<AuditLogItem>>('/audit/logs/')
      .then((res) => setLogs(res.data.results))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <PageHeader
        eyebrow="Security & Governance Trail"
        title="Audit & Activity Logs"
        description="Immutable activity trace across authentication, rate changes, model trainings, corrections, and report exports."
      />
      <SectionCard padded={false} className="overflow-x-auto">
        {loading ? (
          <div className="flex justify-center py-14">
            <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
          </div>
        ) : (
          <table className="w-full text-left text-xs border-collapse min-w-[780px]">
            <thead>
              <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
                <th className="py-3 px-4">Timestamp</th>
                <th className="py-3 px-4">Actor</th>
                <th className="py-3 px-4">Action</th>
                <th className="py-3 px-4">Resource</th>
                <th className="py-3 px-4">Description</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-paper-200">
              {logs.map((l) => (
                <tr key={l.id}>
                  <td className="py-3 px-4 font-mono text-sage-600">{formatDateTime(l.created_at)}</td>
                  <td className="py-3 px-4 font-medium text-forest-900">{l.user_email}</td>
                  <td className="py-3 px-4">
                    <Badge variant="sage">
                      <Shield className="h-3 w-3" /> {l.action}
                    </Badge>
                  </td>
                  <td className="py-3 px-4 font-mono text-sage-700">{l.resource_type}</td>
                  <td className="py-3 px-4 text-charcoal-700">{l.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </SectionCard>
    </div>
  );
};
