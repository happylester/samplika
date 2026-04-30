from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from fastapi.responses import StreamingResponse
from io import BytesIO

from app.database import get_db
from app.schemas.sample import (
    WithdrawalCreate, WithdrawalResponse,
    StatisticsResponse,
    ReportCreate, ReportResponse
)
from app.services.sample_service import WithdrawalService, StatisticsService
from app.services.report_service import ReportService

router = APIRouter(prefix="/withdrawals", tags=["withdrawals"])


@router.post("/", response_model=WithdrawalResponse)
def create_withdrawal(
    withdrawal: WithdrawalCreate,
    db: Session = Depends(get_db)
):
    try:
        return WithdrawalService.create_withdrawal(db, withdrawal)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/sample/{sample_id}", response_model=List[WithdrawalResponse])
def get_sample_withdrawals(
    sample_id: int,
    start_date: datetime = None,
    end_date: datetime = None,
    purpose: str = None,
    db: Session = Depends(get_db)
):
    return WithdrawalService.get_sample_withdrawals(
        db, sample_id, start_date, end_date, purpose
    )


@router.get("/series/{series_id}", response_model=List[WithdrawalResponse])
def get_series_withdrawals(
    series_id: int,
    start_date: datetime = None,
    end_date: datetime = None,
    purpose: str = None,
    db: Session = Depends(get_db)
):
    return WithdrawalService.get_series_withdrawals(
        db, series_id, start_date, end_date, purpose
    )


@router.get("/statistics", response_model=StatisticsResponse)
def get_statistics(
    start_date: datetime = None,
    end_date: datetime = None,
    db: Session = Depends(get_db)
):
    return StatisticsService.get_statistics(db, start_date, end_date)


@router.get("/reports", response_model=List[ReportResponse])
def get_reports(
    report_type: str = None,
    start_date: datetime = None,
    end_date: datetime = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return ReportService.get_reports(db, report_type, start_date, end_date, skip, limit)


@router.post("/reports", response_model=ReportResponse)
def generate_report(
    report: ReportCreate,
    db: Session = Depends(get_db)
):
    return ReportService.generate_report(db, report)


@router.get("/reports/{report_id}")
def get_report(report_id: int, db: Session = Depends(get_db)):
    report = ReportService.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.get("/reports/{report_id}/pdf")
def generate_report_pdf(report_id: int, db: Session = Depends(get_db)):
    """Generate PDF version of the report"""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.pdfgen import canvas
    
    report = ReportService.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=12,
        alignment=1,  # Center
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12,
    )
    
    story = []
    
    # Title
    story.append(Paragraph("Samplika - Отчёт", title_style))
    story.append(Paragraph(f"Тип: {report.report_type.replace('_', ' ').title()}", subtitle_style))
    story.append(Paragraph(f"Номер: {report.report_number}", styles['Normal']))
    story.append(Paragraph(f"Дата: {report.generated_date.strftime('%d.%m.%Y %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 0.5*cm))
    
    # Summary
    if report.summary:
        story.append(Paragraph("Сводка:", subtitle_style))
        story.append(Paragraph(report.summary.replace('\n', '<br/>'), styles['Normal']))
        story.append(Spacer(1, 0.5*cm))
    
    # Content (parse JSON if string)
    import json
    try:
        content_data = json.loads(report.content) if isinstance(report.content, str) else report.content
        if isinstance(content_data, dict):
            for key, value in content_data.items():
                if key != 'summary' and value:
                    story.append(Paragraph(f"{key.replace('_', ' ').title()}", subtitle_style))
                    if isinstance(value, list) and len(value) > 0 and isinstance(value[0], dict):
                        # Create table for list of dicts
                        headers = list(value[0].keys())
                        table_data = [headers]
                        for item in value[:50]:  # Limit to 50 rows
                            table_data.append([str(item.get(h, '')) for h in headers])
                        
                        table = Table(table_data, repeatRows=1)
                        table.setStyle(TableStyle([
                            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
                            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                            ('FONTSIZE', (0, 0), (-1, 0), 10),
                            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f9fafb')),
                            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')]),
                        ]))
                        story.append(table)
                    else:
                        story.append(Paragraph(str(value), styles['Normal']))
                    story.append(Spacer(1, 0.3*cm))
    except:
        story.append(Paragraph(report.content[:2000] if report.content else 'No content', styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    
    filename = f"{report.report_number}.pdf"
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
