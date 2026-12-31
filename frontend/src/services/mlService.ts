import { api } from './api';
import { ModelIntelligenceOverview, PaginatedResponse } from '../types';

export interface PredictionFeedbackItem {
  id: string;
  assessment: string;
  assessment_reference: string;
  submitted_by_name: string | null;
  predicted_category: string;
  predicted_confidence: number;
  corrected_category: string;
  corrected_subtype: string;
  model_version: string;
  comment: string;
  is_reviewed: boolean;
  created_at: string;
}

export const mlService = {
  async getOverview(): Promise<ModelIntelligenceOverview> {
    const res = await api.get<ModelIntelligenceOverview>('/ml/overview/');
    return res.data;
  },
  async triggerTraining(payload: { task: 'classification' | 'regression'; epochs?: number; cv_folds?: number }) {
    const res = await api.post('/ml/train/', payload);
    return res.data;
  },
  async listFeedback(): Promise<PredictionFeedbackItem[]> {
    const res = await api.get<PaginatedResponse<PredictionFeedbackItem>>('/ml/feedback/');
    return res.data.results;
  },
  async scanLocalDataset(path?: string) {
    const res = await api.post('/ml/datasets/scan_local/', path ? { path } : {});
    return res.data;
  },
};
