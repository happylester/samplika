"""Depletion risk analysis module."""

from typing import Dict, Optional
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.sample import Sample, Withdrawal, SampleStatus


def analyze_depletion_risk(
    db: Session,
    sample_id: int,
    program_end_date: Optional[str] = None
) -> Dict:
    """Analyze risk of sample depletion before program completion."""
    
    sample = db.execute(
        """
        SELECT s.id, s.sample_number, s.current_quantity, s.initial_quantity,
               s.status, s.series_id
        FROM samples s
        WHERE s.id = :sample_id
        """,
        {"sample_id": sample_id}
    ).fetchone()
    
    if not sample:
        return {
            "sample_id": sample_id,
            "sample_name": "Не найден",
            "risk_level": "unknown",
            "recommended_action": "Sample not found"
        }
    
    sample_id_db, sample_number, current_qty, initial_qty, status, series_id = sample
    
    if status == SampleStatus.DEPLETED or current_qty <= 0:
        return {
            "sample_id": sample_id,
            "sample_name": f"Образец {sample_number}",
            "risk_level": "critical",
            "current_quantity": 0,
            "average_monthly_consumption": 0,
            "months_until_depletion": 0,
            "program_end_date": program_end_date,
            "recommended_action": "Образец уже исчерпан. Требуется новое выделение или замена."
        }
    
    series_info = db.execute(
        """
        SELECT p.name FROM series s
        JOIN products p ON s.product_id = p.id
        WHERE s.id = :series_id
        """,
        {"series_id": series_id}
    ).scalar()
    
    sample_name = f"{series_info} - {sample_number}" if series_info else f"Образец {sample_number}"
    
    if not program_end_date:
        program_end_date = (date.today() + relativedelta(years=1)).strftime("%Y-%m-%d")
    
    try:
        program_end = datetime.strptime(program_end_date, "%Y-%m-%d").date()
    except ValueError:
        program_end = date.today() + relativedelta(years=1)
        program_end_date = program_end.strftime("%Y-%m-%d")
    
    months_remaining = max(1, (program_end - date.today()).days / 30)
    
    withdrawals = db.execute(
        """
        SELECT quantity, withdrawal_date
        FROM withdrawals
        WHERE sample_id = :sample_id
        ORDER BY withdrawal_date DESC
        LIMIT 12
        """,
        {"sample_id": sample_id}
    ).fetchall()
    
    if len(withdrawals) >= 2:
        total_consumed = sum(w[0] for w in withdrawals)
        if withdrawals and withdrawals[-1][1]:
            months_span = max(1, (withdrawals[0][1] - withdrawals[-1][1]).days / 30)
            avg_consumption = total_consumed / months_span
        else:
            avg_consumption = total_consumed / max(1, len(withdrawals))
    else:
        avg_consumption = 10
    
    if avg_consumption > 0:
        months_until_depletion = current_qty / avg_consumption
    else:
        months_until_depletion = float('inf')
    
    if months_until_depletion <= months_remaining * 0.3:
        risk_level = "critical"
        recommended_action = f"КРИТИЧЕСКИЙ РИСК: Образец исчерпается через {months_until_depletion:.1f} мес. Необходимо немедленно запросить дополнительное выделение."
    elif months_until_depletion <= months_remaining * 0.6:
        risk_level = "high"
        recommended_action = f"ВЫСОКИЙ РИСК: Образец может исчерпаться через {months_until_depletion:.1f} мес. Рекомендуется запланировать дополнительное выделение."
    elif months_until_depletion <= months_remaining:
        risk_level = "medium"
        recommended_action = f"СРЕДНИЙ РИСК: Образец будет исчерпан примерно через {months_until_depletion:.1f} мес. Рекомендуется мониторинг расхода."
    else:
        risk_level = "low"
        recommended_action = f"НИЗКИЙ РИСК: Достаточно образцов на программу ({months_until_depletion:.1f} мес. запаса). Продолжить мониторинг."
    
    return {
        "sample_id": sample_id,
        "sample_name": sample_name,
        "risk_level": risk_level,
        "months_until_depletion": round(months_until_depletion, 1) if months_until_depletion != float('inf') else None,
        "current_quantity": current_qty,
        "average_monthly_consumption": round(avg_consumption, 2),
        "program_end_date": program_end_date,
        "remaining_program_months": round(months_remaining, 1),
        "recommended_action": recommended_action
    }
