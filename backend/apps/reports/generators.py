"""Local PDF, CSV, and Excel report generator using ReportLab & OpenPyXL."""

from __future__ import annotations

import csv
import io
from datetime import datetime, timezone
from typing import Iterable

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image as RLImage
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


FOREST_DARK = colors.HexColor("#173127")
FOREST_MID = colors.HexColor("#274C3B")
COPPER = colors.HexColor("#B8734A")
IVORY = colors.HexColor("#F5F1E8")
SAGE_LIGHT = colors.HexColor("#E7ECE6")
CHARCOAL = colors.HexColor("#1C1F1D")


def generate_assessment_pdf_bytes(assessment) -> bytes:
    """Build a polished single-assessment valuation PDF entirely locally."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"RecycLens AI Valuation Report - {assessment.reference_code}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "RCLTitle", parent=styles["Heading1"], fontSize=20, textColor=FOREST_DARK, spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "RCLSub", parent=styles["Normal"], fontSize=9.5, textColor=colors.HexColor("#4B5B53"), spaceAfter=10
    )
    section_style = ParagraphStyle(
        "RCLSection", parent=styles["Heading2"], fontSize=12, textColor=FOREST_DARK, spaceBefore=10, spaceAfter=5
    )
    body_style = ParagraphStyle("RCLBody", parent=styles["Normal"], fontSize=9, textColor=CHARCOAL, leading=13)
    disclaimer_style = ParagraphStyle(
        "RCLDisc", parent=styles["Normal"], fontSize=7.5, textColor=colors.HexColor("#5C635F"), leading=10
    )

    story = []

    # Header band
    header_data = [
        [
            Paragraph("<b>RecycLens AI</b><br/><font size='8' color='#D8DFD4'>Recycling Intelligence Laboratory — Local Valuation Report</font>", ParagraphStyle("H", textColor=colors.white, fontSize=15, leading=19)),
            Paragraph(f"<b>{assessment.reference_code}</b><br/><font size='8' color='#D8DFD4'>{assessment.created_at.strftime('%Y-%m-%d %H:%M UTC')}</font>", ParagraphStyle("HR", textColor=colors.white, fontSize=10, alignment=2, leading=14)),
        ]
    ]
    header_tbl = Table(header_data, colWidths=[115 * mm, 59 * mm])
    header_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), FOREST_DARK),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 11),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 11),
            ]
        )
    )
    story.append(header_tbl)
    story.append(Spacer(1, 10))

    # Material summary + optional embedded image
    val = assessment.valuation
    qual = assessment.quality
    qty = assessment.quantity
    rec = assessment.recommendation

    story.append(Paragraph(f"{assessment.subtype.name}", title_style))
    story.append(
        Paragraph(
            f"Category: <b>{assessment.category.name}</b> &nbsp;|&nbsp; "
            f"Prepared for: <b>{assessment.user.full_name if assessment.user else 'Platform User'}</b> &nbsp;|&nbsp; "
            f"Organization: <b>{assessment.organization.name if assessment.organization else 'Independent'}</b>",
            subtitle_style,
        )
    )

    # KPI Highlight Strip
    kpi_data = [
        ["EST. NET RECOVERY VALUE", "QUALITY GRADE", "CLASSIFICATION CONF.", "RECOVERABLE WEIGHT"],
        [
            f"{val.currency} {float(val.estimated_net_recovery_value):,.2f}",
            f"{qual.quality_grade.title()} ({float(qual.overall_score):.1f}/100)",
            f"{assessment.classification_confidence * 100:.1f}%",
            f"{float(val.recoverable_weight_kg):.2f} kg ({float(val.recoverable_pct):.1f}%)",
        ],
    ]
    kpi_tbl = Table(kpi_data, colWidths=[45 * mm, 45 * mm, 42 * mm, 42 * mm])
    kpi_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), SAGE_LIGHT),
                ("BACKGROUND", (0, 1), (-1, 1), IVORY),
                ("TEXTCOLOR", (0, 0), (-1, 0), FOREST_MID),
                ("TEXTCOLOR", (0, 1), (-1, 1), FOREST_DARK),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 7),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 1), (-1, 1), 11),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("PADDING", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CFD7CD")),
            ]
        )
    )
    story.append(kpi_tbl)
    story.append(Spacer(1, 10))

    # Embed uploaded image if present on local disk
    if assessment.image and assessment.image.image:
        try:
            img_path = assessment.image.image.path
            rl_img = RLImage(img_path, width=62 * mm, height=46 * mm, kind="proportional")
            info_rows = [
                ["Original Filename", assessment.image.original_filename],
                ["Dimensions", f"{assessment.image.width} × {assessment.image.height} px"],
                ["Predicted Category", f"{assessment.predicted_category_code} ({assessment.confidence_band})"],
                ["Classifier Version", assessment.classifier_model_version or "Untrained"],
                ["Manual Override", "Yes" if assessment.was_manually_corrected else "No"],
            ]
            info_tbl = Table(info_rows, colWidths=[38 * mm, 70 * mm])
            info_tbl.setStyle(
                TableStyle(
                    [
                        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                        ("TEXTCOLOR", (0, 0), (0, -1), FOREST_MID),
                        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, SAGE_LIGHT]),
                        ("PADDING", (0, 0), (-1, -1), 5),
                        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DCE2DA")),
                    ]
                )
            )
            wrap_tbl = Table([[rl_img, info_tbl]], colWidths=[66 * mm, 108 * mm])
            wrap_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
            story.append(wrap_tbl)
            story.append(Spacer(1, 8))
        except Exception:
            pass

    # Valuation Breakdown Table
    story.append(Paragraph("Transparent Valuation Breakdown", section_style))
    val_rows = [
        ["Component", "Value", "Notes"],
        ["Entered Weight", f"{float(qty.entered_value):,.2f} {qty.entered_unit}", f"Gross: {float(qty.gross_weight_kg):.2f} kg"],
        ["Packaging Deduction", f"{float(qty.packaging_weight_kg):.2f} kg", f"Net Weight: {float(qty.net_weight_kg):.2f} kg"],
        ["Contamination", f"{float(qual.contamination_pct):.1f}%", f"Moisture: {float(qual.moisture_level):.1f}% | Purity: {float(qual.estimated_purity_pct):.1f}%"],
        ["Recoverable Weight", f"{float(val.recoverable_weight_kg):.2f} kg", f"Loss: {float(val.material_loss_kg):.2f} kg ({100 - float(val.recoverable_pct):.1f}%)"],
        ["Base Local Rate", f"{val.currency} {float(val.base_material_rate_per_kg):.4f}/kg", val.rate_source],
        ["Quality-Adjusted Rate", f"{val.currency} {float(val.quality_adjusted_rate_per_kg):.4f}/kg", f"Multiplier: {float(val.quality_multiplier):.2f}×"],
        ["Gross Material Value", f"{val.currency} {float(val.gross_material_value):,.2f}", val.formula_breakdown.get("gross_expression", "")],
        ["Processing Cost", f"- {val.currency} {float(val.processing_cost):,.2f}", f"{val.currency} {float(val.processing_cost_per_kg):.4f}/kg"],
        ["Estimated Net Recovery Value", f"{val.currency} {float(val.estimated_net_recovery_value):,.2f}", f"Range: {val.currency} {float(val.confidence_range_low):,.2f} – {float(val.confidence_range_high):,.2f}"],
    ]
    val_tbl = Table(val_rows, colWidths=[48 * mm, 46 * mm, 80 * mm])
    val_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), FOREST_MID),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.2),
                ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, IVORY]),
                ("BACKGROUND", (0, -1), (-1, -1), SAGE_LIGHT),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("TEXTCOLOR", (0, -1), (-1, -1), FOREST_DARK),
                ("PADDING", (0, 0), (-1, -1), 5.5),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CFD7CD")),
            ]
        )
    )
    story.append(val_tbl)

    # Recommendation Section
    story.append(Paragraph(f"Recovery Recommendation: {rec.method_label}", section_style))
    story.append(Paragraph(rec.reason, body_style))
    if rec.quality_improvement_tips:
        tips_html = "<br/>".join(f"• {t}" for t in rec.quality_improvement_tips)
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<b>Quality Improvement Opportunities:</b><br/>{tips_html}", body_style))
    if rec.safety_notes:
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<b>Safety Guidance:</b> {rec.safety_notes}", body_style))

    # Footer / Disclaimer
    story.append(Spacer(1, 14))
    story.append(
        Paragraph(
            f"<b>Model Provenance:</b> Regression model: {val.model_algorithm} ({val.model_version or 'formula'}). "
            f"Generated locally at {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} with zero external APIs.<br/>"
            f"<b>Disclaimer:</b> {val.disclaimer} {qual.data_provenance_notice}",
            disclaimer_style,
        )
    )

    doc.build(story)
    return buf.getvalue()


def generate_assessments_csv_bytes(assessments: Iterable) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Reference Code",
            "Date (UTC)",
            "Category",
            "Subtype",
            "Confidence (%)",
            "Manual Correction",
            "Quality Score",
            "Quality Grade",
            "Contamination (%)",
            "Net Weight (kg)",
            "Recoverable Weight (kg)",
            "Base Rate ($/kg)",
            "Quality-Adj Rate ($/kg)",
            "Gross Value",
            "Processing Cost",
            "Net Recovery Value",
            "Currency",
            "Recommended Method",
            "Model Version",
        ]
    )
    for a in assessments:
        writer.writerow(
            [
                a.reference_code,
                a.created_at.strftime("%Y-%m-%d %H:%M"),
                a.category.name,
                a.subtype.name,
                round(a.classification_confidence * 100, 1),
                "Yes" if a.was_manually_corrected else "No",
                float(a.quality.overall_score),
                a.quality.quality_grade.title(),
                float(a.quality.contamination_pct),
                float(a.quantity.net_weight_kg),
                float(a.valuation.recoverable_weight_kg),
                float(a.valuation.base_material_rate_per_kg),
                float(a.valuation.quality_adjusted_rate_per_kg),
                float(a.valuation.gross_material_value),
                float(a.valuation.processing_cost),
                float(a.valuation.estimated_net_recovery_value),
                a.valuation.currency,
                a.recommendation.method_label,
                a.valuation.model_version or "formula",
            ]
        )
    return buf.getvalue().encode("utf-8-sig")


def generate_assessments_excel_bytes(assessments: Iterable) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Valuation Assessments"

    headers = [
        "Reference",
        "Date (UTC)",
        "Category",
        "Subtype",
        "Confidence %",
        "Quality Score",
        "Grade",
        "Net Weight (kg)",
        "Recoverable (kg)",
        "Gross Value",
        "Processing Cost",
        "Net Recovery Value",
        "Currency",
        "Recommendation",
        "Model Version",
    ]
    ws.append(headers)
    header_fill = PatternFill("solid", fgColor="173127")
    header_font = Font(color="F5F1E8", bold=True, size=10)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for a in assessments:
        ws.append(
            [
                a.reference_code,
                a.created_at.strftime("%Y-%m-%d %H:%M"),
                a.category.name,
                a.subtype.name,
                round(a.classification_confidence * 100, 1),
                float(a.quality.overall_score),
                a.quality.quality_grade.title(),
                float(a.quantity.net_weight_kg),
                float(a.valuation.recoverable_weight_kg),
                float(a.valuation.gross_material_value),
                float(a.valuation.processing_cost),
                float(a.valuation.estimated_net_recovery_value),
                a.valuation.currency,
                a.recommendation.method_label,
                a.valuation.model_version or "formula",
            ]
        )

    for column_cells in ws.columns:
        max_len = max(len(str(c.value or "")) for c in column_cells)
        ws.column_dimensions[column_cells[0].column_letter].width = min(30, max(12, max_len + 3))

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
