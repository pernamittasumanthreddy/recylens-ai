import { api } from './api';
import { MaterialCategory, MaterialRate } from '../types';

export interface RateHistoryRecord {
  id: string;
  subtype: string;
  subtype_code: string;
  subtype_name: string;
  previous_rate_per_kg: string | null;
  new_rate_per_kg: string;
  processing_cost_per_kg: string;
  currency: string;
  reason: string;
  changed_by_name: string;
  created_at: string;
}

export const materialsService = {
  async listCategories(): Promise<MaterialCategory[]> {
    const res = await api.get<MaterialCategory[]>('/materials/categories/');
    return res.data;
  },
  async listRates(): Promise<MaterialRate[]> {
    const res = await api.get<MaterialRate[]>('/materials/rates/');
    return res.data;
  },
  async updateRate(
    id: string,
    payload: { rate_per_kg: string | number; processing_cost_per_kg: string | number; reason?: string }
  ): Promise<MaterialRate> {
    const res = await api.patch<MaterialRate>(`/materials/rates/${id}/`, payload);
    return res.data;
  },
  async getRateHistory(id: string): Promise<RateHistoryRecord[]> {
    const res = await api.get<RateHistoryRecord[]>(`/materials/rates/${id}/history/`);
    return res.data;
  },
};
