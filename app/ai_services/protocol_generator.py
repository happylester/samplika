"""Protocol text generation module."""

from typing import Optional, Dict
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.sample import Sample, WithdrawalPurpose


def generate_withdrawal_protocol(
    db: Session,
    sample_id: int,
    purpose: str,
    analysis_type: str,
    additional_info: Optional[str] = None
) -> Dict:
    """Generate formal text for withdrawal protocol."""
    
    sample = db.execute(
        """
        SELECT s.id, s.sample_number, s.current_quantity, s.initial_quantity,
               s.storage_location, s.storage_zone, s.container_type, s.container_id
        FROM samples s
        WHERE s.id = :sample_id
        """,
        {"sample_id": sample_id}
    ).fetchone()
    
    if not sample:
        return {"protocol_text": "Ошибка: Образец не найден", "error": "Sample not found"}
    
    sample_id_db, sample_number, current_qty, initial_qty, \
    storage_location, storage_zone, container_type, container_id = sample
    
    series_info = db.execute(
        """
        SELECT s.batch_number, s.release_date, s.shelf_life_months, s.expiration_date,
               p.name, p.code, p.manufacturer
        FROM series s
        JOIN products p ON s.product_id = p.id
        WHERE s.id = (SELECT series_id FROM samples WHERE id = :sample_id)
        """,
        {"sample_id": sample_id}
    ).fetchone()
    
    if not series_info:
        return {"protocol_text": "Ошибка: Информация о серии не найдена", "error": "Series not found"}
    
    batch_number, release_date, shelf_life, expiration_date, \
    product_name, product_code, manufacturer = series_info
    
    purpose_map = {
        "stability_test": "испытаний на стабильность",
        "quality_control": "контроля качества",
        "certification": "сертификации",
        "audit": "аудита",
        "research": "исследовательских работ"
    }
    purpose_text = purpose_map.get(purpose, purpose.replace("_", " "))
    
    today = datetime.utcnow().strftime("%d.%m.%Y")
    
    protocol_text = f"""ПРОТОКОЛ ОТБОРА КОНТРОЛЬНЫХ ОБРАЗЦОВ № {sample_number}

Дата составления: {today}

1. ИНФОРМАЦИЯ О ПРОДУКТЕ
   Наименование: {product_name}
   Код продукта: {product_code}
   Производитель: {manufacturer}
   Регистрационный номер серии: {batch_number}
   Дата выпуска: {release_date.strftime('%d.%m.%Y') if release_date else 'Не указана'}
   Срок хранения: {shelf_life} месяцев
   Срок годности до: {expiration_date.strftime('%d.%m.%Y') if expiration_date else 'Не указан'}

2. ИНФОРМАЦИЯ ОБ ОБРАЗЦЕ
   Номер образца: {sample_number}
   Тип контейнера: {container_type}
   Идентификатор контейнера: {container_id}
   Место хранения: {storage_location}, Зона {storage_zone}
   Начальное количество: {initial_qty} шт.
   Текущее количество: {current_qty} шт.

3. ЦЕЛЬ ОТБОРА
   Отбор контрольных образцов проводится для {purpose_text}.

4. ТРЕБОВАНИЯ К АНАЛИЗУ
   Тип анализа: {analysis_type}
   
   Требования:
   - Соблюдение условий транспортировки в соответствии с требованиями хранения
   - Соблюдение сроков проведения анализа
   - Фиксация всех параметров в протоколе испытаний
   - Сохранение пробоотборной документации

5. ДОПОЛНИТЕЛЬНАЯ ИНФОРМАЦИЯ
   {additional_info if additional_info else "Не указано"}

6. ТРЕБОВАНИЯ К ДОКУМЕНТИРОВАНИЮ
   - Результаты анализа должны быть зафиксированы в лабораторном журнале
   - Протокол испытаний должен содержать подписи исполнителя и руководителя
   - Данные должны быть внесены в систему учёта в течение 3 рабочих дней

7. ОСОБЕННОСТИ
   - Образец должен быть отобран в соответствии с регламентом отбора контрольных образцов
   - При обнаружении отклонений условий хранения необходимо составить акт
   - Образец подлежит возврату в место хранения после проведения анализа

Составлен в 2 экземплярах.

_____________________ / _____________________ /
   Подпись                    ФИО

_____________________ / _____________________ /
   Подпись                    ФИО

_____________________ / _____________________ /
   Подпись                    ФИО
"""
    
    return {
        "protocol_text": protocol_text,
        "sample_id": sample_id,
        "sample_number": sample_number,
        "product_name": product_name,
        "generated_at": today
    }
