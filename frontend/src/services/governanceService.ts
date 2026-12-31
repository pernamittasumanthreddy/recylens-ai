import { api } from './api';
import { AuditLogItem, NotificationItem, PaginatedResponse } from '../types';

export const governanceService = {
  async listNotifications(): Promise<NotificationItem[]> {
    const res = await api.get<PaginatedResponse<NotificationItem>>('/notifications/');
    return res.data.results;
  },
  async unreadCount(): Promise<number> {
    const res = await api.get<{ unread_count: number }>('/notifications/unread_count/');
    return res.data.unread_count;
  },
  async markRead(id: string): Promise<void> {
    await api.post(`/notifications/${id}/mark_read/`);
  },
  async markAllRead(): Promise<void> {
    await api.post('/notifications/mark_all_read/');
  },
  async listAuditLogs(params?: Record<string, string>): Promise<AuditLogItem[]> {
    const res = await api.get<PaginatedResponse<AuditLogItem>>('/audit/logs/', { params });
    return res.data.results;
  },
};
