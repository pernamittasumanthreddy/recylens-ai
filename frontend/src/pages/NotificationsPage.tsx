import React, { useEffect, useState } from 'react';
import { Bell, CheckCheck, Loader2 } from 'lucide-react';
import { api } from '../services/api';
import { NotificationItem, PaginatedResponse } from '../types';
import { Badge, Button, PageHeader, SectionCard } from '../components/ui';
import { formatDateTime } from '../utils/formatters';

export const NotificationsPage: React.FC = () => {
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api
      .get<PaginatedResponse<NotificationItem>>('/notifications/')
      .then((res) => setItems(res.data.results))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const markAllRead = async () => {
    await api.post('/notifications/mark_all_read/');
    load();
  };

  return (
    <div>
      <PageHeader
        eyebrow="Operational Alerts"
        title="Notification Center"
        description="High-value discoveries, low-confidence classification alerts, and local model status notices."
        actions={
          <Button size="sm" variant="outline" icon={<CheckCheck className="h-3.5 w-3.5" />} onClick={markAllRead}>
            Mark All Read
          </Button>
        }
      />

      <SectionCard padded={false}>
        {loading ? (
          <div className="flex justify-center py-14">
            <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
          </div>
        ) : (
          <div className="divide-y divide-paper-200">
            {items.map((n) => (
              <div
                key={n.id}
                className={`p-5 flex items-start justify-between gap-4 ${
                  n.is_read ? 'opacity-75' : 'bg-sage-100/40'
                }`}
              >
                <div className="flex items-start gap-3">
                  <Bell className="h-4 w-4 text-forest-700 mt-1 shrink-0" />
                  <div>
                    <div className="flex items-center gap-2">
                      <p className="text-sm font-semibold text-forest-900">{n.title}</p>
                      <Badge variant={n.level === 'warning' ? 'copper' : n.level === 'success' ? 'lime' : 'sage'}>
                        {n.level}
                      </Badge>
                    </div>
                    <p className="text-xs text-charcoal-700 mt-1">{n.message}</p>
                  </div>
                </div>
                <span className="font-mono text-[10px] text-sage-600 shrink-0">
                  {formatDateTime(n.created_at)}
                </span>
              </div>
            ))}
          </div>
        )}
      </SectionCard>
    </div>
  );
};
