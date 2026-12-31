"""Report download endpoints (PDF, CSV, Excel) generated locally."""

from __future__ import annotations

from django.http import HttpResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.core.permissions import ADMIN_AND_MANAGER_ROLES, user_has_role
from apps.reports.generators import (
    generate_assessment_pdf_bytes,
    generate_assessments_csv_bytes,
    generate_assessments_excel_bytes,
)
from apps.valuation.models import MaterialAssessment


def _scoped_assessments(user):
    qs = MaterialAssessment.objects.select_related(
        "user", "organization", "image", "category", "subtype", "quality", "quantity", "valuation", "recommendation"
    )
    if user_has_role(user, ADMIN_AND_MANAGER_ROLES | {"material_inspector"}):
        return qs
    return qs.filter(user=user)


class AssessmentPDFReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, assessment_id):
        assessment = _scoped_assessments(request.user).filter(id=assessment_id).first()
        if not assessment:
            return HttpResponse("Assessment not found.", status=404)
        pdf_bytes = generate_assessment_pdf_bytes(assessment)
        log_audit_event(
            user=request.user,
            action="report.pdf_download",
            resource_type="MaterialAssessment",
            resource_id=str(assessment.id),
            description=f"Downloaded PDF report for {assessment.reference_code}.",
            request=request,
        )
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="RecycLens-{assessment.reference_code}.pdf"'
        return response


class AssessmentsCSVExportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = _scoped_assessments(request.user)[:500]
        csv_bytes = generate_assessments_csv_bytes(qs)
        response = HttpResponse(csv_bytes, content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="RecycLens-Assessments.csv"'
        return response


class AssessmentsExcelExportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = _scoped_assessments(request.user)[:500]
        xlsx_bytes = generate_assessments_excel_bytes(qs)
        response = HttpResponse(
            xlsx_bytes,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="RecycLens-Assessments.xlsx"'
        return response
