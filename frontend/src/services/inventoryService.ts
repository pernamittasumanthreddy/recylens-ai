import { api } from './api';
import { InventoryItem, MaterialBatch, PaginatedResponse } from '../types';

export const inventoryService = {
  async listItems(params?: Record<string, string>): Promise<InventoryItem[]> {
    const res = await api.get<PaginatedResponse<InventoryItem>>('/inventory/items/', { params });
    return res.data.results;
  },
  async listBatches(params?: Record<string, string>): Promise<MaterialBatch[]> {
    const res = await api.get<PaginatedResponse<MaterialBatch>>('/inventory/batches/', { params });
    return res.data.results;
  },
  async createBatch(payload: {
    recycling_center: string;
    category: string;
    subtype: string;
    total_weight_kg: number;
    storage_bay: string;
    status?: string;
  }): Promise<MaterialBatch> {
    const res = await api.post<MaterialBatch>('/inventory/batches/', payload);
    return res.data;
  },
  async updateBatchStatus(id: string, status: string): Promise<MaterialBatch> {
    const res = await api.patch<MaterialBatch>(`/inventory/batches/${id}/`, { status });
    return res.data;
  },
};
