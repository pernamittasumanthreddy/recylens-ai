import { api, downloadAuthenticatedFile } from './api';
import { DashboardOverview } from '../types';

export interface PublicStats {
  material_categories: number;
  total_assessments: number;
  total_estimated_value: number;
  total_weight_kg: number;
  offline_capable: boolean;
  external_apis: number;
}

export const analyticsService = {
  async getDashboardOverview(): Promise<DashboardOverview> {
    const res = await api.get<DashboardOverview>('/analytics/overview/');
    return res.data;
  },
  async getPublicStats(): Promise<PublicStats> {
    const res = await api.get<PublicStats>('/analytics/public-stats/');
    return res.data;
  },
  downloadAssessmentPdf(assessmentId: string, referenceCode: string) {
    return downloadAuthenticatedFile(
      `/reports/assessments/${assessmentId}/pdf/`,
      `RecycLens-${referenceCode}.pdf`
    );
  },
  exportCsv() {
    return downloadAuthenticatedFile('/reports/export/csv/', 'RecycLens-Assessments.csv');
  },
  exportExcel() {
    return downloadAuthenticatedFile('/reports/export/excel/', 'RecycLens-Assessments.xlsx');
  },
};
