"""Shelf life discrepancy analysis module."""

from typing import List, Dict
from sqlalchemy.orm import Session

from app.models.sample import Sample, SampleStatus


def analyze_shelf_life_discrepancies(db: Session) -> List[Dict]:
    """Analyze discrepancies between actual and required storage conditions."""
    
    required_conditions = {
        'ROOM_TEMP': {'temp_min': 15, 'temp_max': 25, 'humidity': 'NORMAL'},
        'REFRIGERATED': {'temp_min': 2, 'temp_max': 8, 'humidity': 'CONTROLLED'},
        'FROZEN': {'temp_min': -25, 'temp_max': -15, 'humidity': 'LOW'},
        'FREEZE_DRIED': {'temp_min': -20, 'temp_max': 25, 'humidity': 'LOW'}
    }
    
    discrepancies = []
    
    samples = db.execute(
        """
        SELECT id, series_id, sample_number, storage_condition, 
               humidity, light_condition, temperature_min, temperature_max,
               current_quantity, initial_quantity, storage_location
        FROM samples 
        WHERE status = 'ACTIVE'
        """
    ).fetchall()
    
    for sample in samples:
        sample_id, series_id, sample_number, storage_cond, humidity, \
        light_cond, temp_min, temp_max, current_qty, initial_qty, location = sample
        
        required = required_conditions.get(storage_cond)
        if not required:
            continue
        
        temp_discrepancy = False
        temp_issue = []
        
        if temp_min is not None and temp_min < required['temp_min']:
            temp_discrepancy = True
            temp_issue.append(f"Мин. температура {temp_min}°C ниже требуемой {required['temp_min']}°C")
        
        if temp_max is not None and temp_max > required['temp_max']:
            temp_discrepancy = True
            temp_issue.append(f"Макс. температура {temp_max}°C выше требуемой {required['temp_max']}°C")
        
        humidity_discrepancy = humidity != required['humidity']
        
        risk_level = "low"
        recommendations = []
        
        if temp_discrepancy and humidity_discrepancy:
            risk_level = "critical"
            recommendations = ["Немедленно переместить в правильные условия", "Оценить влияние на качество образца"]
        elif temp_discrepancy:
            risk_level = "high"
            recommendations = ["Скорректировать температурный режим", "Мониторить образец"]
        elif humidity_discrepancy:
            risk_level = "medium"
            recommendations = ["Отрегулировать влажность", "Проверить герметичность упаковки"]
        
        if temp_discrepancy or humidity_discrepancy:
            product_name = db.execute(
                """
                SELECT p.name FROM series s
                JOIN products p ON s.product_id = p.id
                WHERE s.id = :series_id
                """,
                {"series_id": series_id}
            ).scalar() or "Unknown"
            
            discrepancies.append({
                "sample_id": sample_id,
                "sample_name": f"{product_name} - {sample_number}",
                "series_id": series_id,
                "storage_location": location,
                "actual_conditions": f"Температура: {temp_min}-{temp_max}°C, Влажность: {humidity}",
                "required_conditions": f"Температура: {required['temp_min']}-{required['temp_max']}°C, Влажность: {required['humidity']}",
                "risk_level": risk_level,
                "recommendation": "; ".join(recommendations) if recommendations else "Корректировка условий хранения"
            })
    
    risk_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    discrepancies.sort(key=lambda x: risk_order.get(x["risk_level"], 4))
    
    return discrepancies
