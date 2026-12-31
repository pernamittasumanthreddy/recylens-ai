from django.urls import path

from apps.reports.views import (
    AssessmentPDFReportView,
    AssessmentsCSVExportView,
    AssessmentsExcelExportView,
)

urlpatterns = [
    path("assessments/<uuid:assessment_id>/pdf/", AssessmentPDFReportView.as_view(), name="report-assessment-pdf"),
    path("export/csv/", AssessmentsCSVExportView.as_view(), name="report-export-csv"),
    path("export/excel/", AssessmentsExcelExportView.as_view(), name="report-export-excel"),
]
