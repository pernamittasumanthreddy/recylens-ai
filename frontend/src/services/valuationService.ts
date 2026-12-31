import { api } from './api';
import { AssessmentDetail, AssessmentListItem, PaginatedResponse } from '../types';

export const valuationService = {
  async analyze(formData: FormData): Promise<AssessmentDetail> {
    const res = await api.post<AssessmentDetail>('/valuation/analyze/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  },
  async listAssessments(params?: Record<string, string>): Promise<PaginatedResponse<AssessmentListItem>> {
    const res = await api.get<PaginatedResponse<AssessmentListItem>>('/valuation/assessments/', { params });
    return res.data;
  },
  async getAssessment(id: string): Promise<AssessmentDetail> {
    const res = await api.get<AssessmentDetail>(`/valuation/assessments/${id}/`);
    return res.data;
  },
  async correctClassification(
    id: string,
    payload: { category_code: string; subtype_code: string; comment?: string }
  ): Promise<AssessmentDetail> {
    const res = await api.post<AssessmentDetail>(
      `/valuation/assessments/${id}/correct_classification/`,
      payload
    );
    return res.data;
  },
  async removeAssessment(id: string): Promise<void> {
    await api.delete(`/valuation/assessments/${id}/`);
  },
};
