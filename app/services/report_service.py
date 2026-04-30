from datetime import datetime, timedelta
from typing import List, Optional
import json
from sqlalchemy.orm import Session
from dateutil.relativedelta import relativedelta

from app.models.sample import Sample, Series, Withdrawal, Reminder
from app.schemas.sample import ConsumptionForecastCreate, ReportCreate, ReminderCreate
from app.services.ai_service import AIService


class ReminderService:
    @staticmethod
    def get_pending_reminders(db: Session) -> List[Reminder]:
        now = datetime.utcnow()
        return db.query(Reminder).filter(
            Reminder.is_sent == "pending",
            Reminder.scheduled_date <= now
        ).all()
    
    @staticmethod
    def create_reminder(db: Session, reminder: ReminderCreate) -> Reminder:
        db_reminder = Reminder(
            sample_id=reminder.sample_id,
            series_id=reminder.series_id,
            reminder_type=reminder.reminder_type,
            scheduled_date=reminder.scheduled_date,
            priority=reminder.priority,
            message=reminder.message or "",
            ai_generated=reminder.ai_generated,
            ai_analysis=reminder.ai_analysis,
        )
        db.add(db_reminder)
        db.commit()
        db.refresh(db_reminder)
        return db_reminder
    
    @staticmethod
    def mark_reminder_sent(db: Session, reminder_id: int) -> bool:
        reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
        if not reminder:
            return False
        
        reminder.is_sent = "sent"
        reminder.sent_at = datetime.utcnow()
        db.commit()
        return True
    
    @staticmethod
    def get_reminder_by_id(db: Session, reminder_id: int) -> Optional[Reminder]:
        return db.query(Reminder).filter(Reminder.id == reminder_id).first()


class ForecastService:
    @staticmethod
    def get_product_forecasts(
        db: Session,
        product_id: int
    ) -> List:
        from app.models.report import ConsumptionForecast
        
        return db.query(ConsumptionForecast).join(Series).filter(
            Series.product_id == product_id
        ).order_by(ConsumptionForecast.forecast_date.desc()).all()
    
    @staticmethod
    def create_forecast(
        db: Session,
        forecast: ConsumptionForecastCreate
    ):
        from app.models.report import ConsumptionForecast
        
        sample = db.query(Sample).filter(Sample.id == forecast.sample_id).first()
        if not sample:
            raise ValueError("Sample not found")
        
        series = db.query(Series).filter(Series.id == sample.series_id).first()
        
        withdrawals = db.query(Withdrawal).filter(
            Withdrawal.sample_id == forecast.sample_id
        ).order_by(Withdrawal.withdrawal_date.desc()).limit(12).all()
        
        if len(withdrawals) < 2:
            avg_consumption = 10
            confidence = 0.3
        else:
            total_consumed = sum(w.quantity for w in withdrawals)
            months_span = max(1, (withdrawals[0].withdrawal_date - withdrawals[-1].withdrawal_date).days / 30)
            avg_consumption = total_consumed / months_span
            confidence = min(0.95, len(withdrawals) / 12)
        
        if avg_consumption > 0:
            months_until_depletion = sample.current_quantity / avg_consumption
            depletion_date = datetime.utcnow() + relativedelta(months=months_until_depletion)
        else:
            depletion_date = None
        
        monthly_breakdown = ForecastService._generate_monthly_breakdown(
            sample.current_quantity, avg_consumption, forecast.forecast_period_months
        )
        
        ai_service = AIService()
        assumptions = ai_service.generate_consumption_assumptions(sample, withdrawals)
        
        db_forecast = ConsumptionForecast(
            sample_id=forecast.sample_id,
            series_id=series.id,
            current_quantity=sample.current_quantity,
            avg_monthly_consumption=round(avg_consumption, 2),
            projected_depletion_date=depletion_date,
            depletion_confidence=round(confidence, 2),
            forecast_period_months=forecast.forecast_period_months,
            monthly_breakdown=monthly_breakdown,
            assumptions=assumptions,
            generated_by_ai=True,
        )
        
        db.add(db_forecast)
        db.commit()
        db.refresh(db_forecast)
        
        return db_forecast
    
    @staticmethod
    def _generate_monthly_breakdown(
        current_quantity: int,
        avg_consumption: float,
        months: int
    ) -> str:
        breakdown = []
        remaining = current_quantity
        
        for i in range(1, months + 1):
            consumed = min(remaining, int(avg_consumption))
            remaining -= consumed
            breakdown.append(f"Месяц {i}: расход {consumed}, остаток {remaining}")
            
            if remaining <= 0:
                break
        
        return "\n".join(breakdown)


class ReportService:
    @staticmethod
    def get_reports(
        db: Session,
        report_type: str = None,
        start_date: datetime = None,
        end_date: datetime = None,
        skip: int = 0,
        limit: int = 100
    ) -> List:
        from app.models.report import Report
        
        query = db.query(Report)
        
        if report_type:
            query = query.filter(Report.report_type == report_type)
        if start_date:
            query = query.filter(Report.generated_date >= start_date)
        if end_date:
            query = query.filter(Report.generated_date <= end_date)
        
        return query.order_by(Report.generated_date.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def generate_report(
        db: Session,
        report: ReportCreate
    ):
        from app.models.report import Report
        import json
        
        ai_service = AIService()
        
        if report.report_type in ("inventory_summary", "summary"):
            content, summary = ReportService._generate_inventory_report(db, report)
        elif report.report_type == "expiration_report":
            content, summary = ReportService._generate_expiration_report(db, report)
        elif report.report_type == "withdrawal_history":
            content, summary = ReportService._generate_withdrawal_report(db, report)
        elif report.report_type == "audit_trail":
            content, summary = ReportService._generate_audit_report(db, report)
        elif report.report_type == "consumption_forecast":
            content, summary = ReportService._generate_forecast_report(db, report)
        else:
            raise ValueError(f"Unknown report type: {report.report_type}")
        
        from datetime import datetime
        import random
        report_number = f"RPT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}"
        
        db_report = Report(
            report_type=report.report_type,
            report_number=report_number,
            period_start=report.period_start,
            period_end=report.period_end,
            content=content,
            summary=summary,
            generated_by="system",
            status="completed",
        )
        
        db.add(db_report)
        db.commit()
        db.refresh(db_report)
        
        return db_report
    
    @staticmethod
    def get_report(db: Session, report_id: int):
        from app.models.report import Report
        return db.query(Report).filter(Report.id == report_id).first()
    
    @staticmethod
    def _generate_inventory_report(db: Session, report: ReportCreate) -> tuple:
        import json
        from app.models.sample import Product
        samples = db.query(Sample).all()
        series = db.query(Series).all()
        products = db.query(Product).all()
        
        summary = f"Сводка по остаткам\n"
        summary += f"Всего продуктов: {len(products)}\n"
        summary += f"Всего серий: {len(series)}\n"
        summary += f"Всего образцов: {len(samples)}\n"
        
        by_status = {}
        for sample in samples:
            status = sample.status.value
            by_status[status] = by_status.get(status, 0) + 1
        
        summary += "\nПо статусам:\n"
        for status, count in by_status.items():
            summary += f"  {status}: {count}\n"
        
        content = json.dumps({
            "samples": [
                {
                    "registry_number": s.series.registry_number,
                    "name": s.series.product.name,
                    "sample_number": s.sample_number,
                    "current_quantity": s.current_quantity,
                    "unit": s.unit,
                    "status": s.status.value,
                    "storage_location": s.storage_location,
                }
                for s in samples
            ],
            "summary": by_status
        }, indent=2, default=str, ensure_ascii=False)
        
        return content, summary
    
    @staticmethod
    def _generate_expiration_report(db: Session, report: ReportCreate) -> tuple:
        import json
        from dateutil.relativedelta import relativedelta
        
        now = datetime.utcnow()
        end_period = report.period_end or now + relativedelta(months=6)
        
        expiring = db.query(Sample).join(Series).filter(
            Series.expiration_date >= now,
            Series.expiration_date <= end_period
        ).order_by(Series.expiration_date).all()
        
        summary = f"Отчёт об истечении срока\n"
        summary += f"Период: {now.strftime('%Y-%m-%d')} - {end_period.strftime('%Y-%m-%d')}\n"
        summary += f"Истекающих образцов: {len(expiring)}\n"
        
        content = json.dumps({
            "period": {
                "start": now.strftime('%Y-%m-%d'),
                "end": end_period.strftime('%Y-%m-%d'),
            },
            "expiring_samples": [
                {
                    "registry_number": s.series.registry_number,
                    "series": s.series.batch_number,
                    "product": s.series.product.name,
                    "sample_number": s.sample_number,
                    "expiration_date": s.series.expiration_date.strftime('%Y-%m-%d'),
                    "current_quantity": s.current_quantity,
                    "days_remaining": (s.series.expiration_date - now).days,
                }
                for s in expiring
            ]
        }, indent=2, default=str, ensure_ascii=False)
        
        return content, summary
    
    @staticmethod
    def _generate_withdrawal_report(db: Session, report: ReportCreate) -> tuple:
        import json
        from app.models.sample import Withdrawal
        
        query = db.query(Withdrawal)
        if report.period_start:
            query = query.filter(Withdrawal.withdrawal_date >= report.period_start)
        if report.period_end:
            query = query.filter(Withdrawal.withdrawal_date <= report.period_end)
        
        withdrawals = query.order_by(Withdrawal.withdrawal_date.desc()).all()
        
        summary = f"История отборов\n"
        summary += f"Период: {report.period_start or 'с начала'} - {report.period_end or 'по настоящее время'}\n"
        summary += f"Всего отборов: {len(withdrawals)}\n"
        
        by_purpose = {}
        for w in withdrawals:
            purpose = w.purpose.value
            by_purpose[purpose] = by_purpose.get(purpose, 0) + 1
        
        summary += "\nПо целям:\n"
        for purpose, count in by_purpose.items():
            summary += f"  {purpose}: {count}\n"
        
        content = json.dumps({
            "period": {
                "start": report.period_start.strftime('%Y-%m-%d') if report.period_start else "с начала",
                "end": report.period_end.strftime('%Y-%m-%d') if report.period_end else "по настоящее время",
            },
            "withdrawals": [
                {
                    "date": w.withdrawal_date.strftime('%Y-%m-%d'),
                    "sample": w.sample.sample_number,
                    "series": w.series.batch_number,
                    "quantity": w.quantity,
                    "purpose": w.purpose.value,
                    "analysis_type": w.analysis_type,
                    "lab": w.lab_name,
                }
                for w in withdrawals
            ],
            "by_purpose": by_purpose
        }, indent=2, default=str, ensure_ascii=False)
        
        return content, summary
    
    @staticmethod
    def _generate_audit_report(db: Session, report: ReportCreate) -> tuple:
        import json
        from app.models.sample import AuditLog
        
        query = db.query(AuditLog)
        if report.period_start:
            query = query.filter(AuditLog.changed_at >= report.period_start)
        if report.period_end:
            query = query.filter(AuditLog.changed_at <= report.period_end)
        
        logs = query.order_by(AuditLog.changed_at.desc()).all()
        
        summary = f"Аудитная трасса\n"
        summary += f"Период: {report.period_start or 'с начала'} - {report.period_end or 'по настоящее время'}\n"
        summary += f"Всего изменений: {len(logs)}\n"
        
        content = json.dumps({
            "period": {
                "start": report.period_start.strftime('%Y-%m-%d') if report.period_start else "с начала",
                "end": report.period_end.strftime('%Y-%m-%d') if report.period_end else "по настоящее время",
            },
            "changes": [
                {
                    "timestamp": l.changed_at.strftime('%Y-%m-%d %H:%M:%S'),
                    "entity": l.entity_type,
                    "entity_id": l.entity_id,
                    "action": l.action,
                    "changed_by": l.changed_by,
                    "reason": l.change_reason,
                }
                for l in logs
            ]
        }, indent=2, default=str, ensure_ascii=False)
        
        return content, summary
    
    @staticmethod
    def _generate_forecast_report(db: Session, report: ReportCreate) -> tuple:
        import json
        from app.models.report import ConsumptionForecast
        
        forecasts = db.query(ConsumptionForecast).all()
        
        summary = f"Прогноз расходов\n"
        summary += f"Всего прогнозов: {len(forecasts)}\n"
        
        at_risk = [f for f in forecasts if f.projected_depletion_date and f.projected_depletion_date < datetime.utcnow() + relativedelta(months=6)]
        summary += f"Критических (менее 6 месяцев): {len(at_risk)}\n"
        
        content = json.dumps({
            "forecasts": [
                {
                    "sample": f.sample.sample_number,
                    "series": f.series.batch_number,
                    "current_quantity": f.current_quantity,
                    "avg_monthly_consumption": f.avg_monthly_consumption,
                    "projected_depletion": f.projected_depletion_date.strftime('%Y-%m-%d') if f.projected_depletion_date else None,
                    "confidence": f.depletion_confidence,
                }
                for f in forecasts
            ],
            "at_risk_count": len(at_risk)
        }, indent=2, default=str, ensure_ascii=False)
        
        return content, summary
