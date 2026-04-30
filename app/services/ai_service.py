from datetime import datetime
from typing import Optional
from app.models.sample import Sample


class AIService:
    """AI сервис для генерации умных уведомлений"""
    
    def __init__(self):
        self.api_key = None
        self.model = "gpt-4"
    
    def generate_expiration_reminder(self, sample: Sample, days_remaining: int) -> str:
        """Генерация AI-напоминания об истечении срока"""
        
        if days_remaining <= 7:
            urgency = "критически важно"
            action = "немедленно провести отбор и тестирование"
        elif days_remaining <= 14:
            urgency = "важно"
            action = "запланировать отбор в ближайшие дни"
        else:
            urgency = "рекомендуется"
            action = "подготовить план отбора"
        
        message = (
            f"Образец {sample.registry_number} ({sample.name}) "
            f"истекает через {days_remaining} дней ({sample.expiration_date.strftime('%Y-%m-%d')}). "
            f"Срок хранения: {urgency}. "
            f"Рекомендуется {action}. "
            f"Текущий остаток: {sample.current_quantity} {sample.unit}. "
            f"Условия хранения: {sample.storage_condition.value}. "
            f"Местоположение: {sample.storage_location}."
        )
        
        return message
    
    def generate_scheduled_test_reminder(self, sample: Sample) -> str:
        """Генерация AI-напоминания о плановом отборе"""
        
        test_frequency = self._calculate_test_frequency(sample)
        
        message = (
            f"Плановый отбор для образца {sample.registry_number} {sample.name}. "
            f"Рекомендуемая частота проверок: каждые {test_frequency} дней. "
            f"Текущий статус: {sample.status.value}. "
            f"Остаток: {sample.current_quantity} {sample.unit}. "
            f"Условия хранения: {sample.storage_condition.value}. "
            f"Дата регистрации: {sample.registration_date.strftime('%Y-%m-%d')}. "
            f"Дата истечения: {sample.expiration_date.strftime('%Y-%m-%d') if sample.expiration_date else 'Не установлена'}."
        )
        
        return message
    
    def generate_low_quantity_reminder(self, sample: Sample) -> str:
        """Генерация AI-напоминания о низком остатке"""
        
        percentage = (sample.current_quantity / sample.initial_quantity) * 100
        
        message = (
            f"ВНИМАНИЕ: Низкий остаток образца {sample.registry_number} {sample.name}. "
            f"Осталось {sample.current_quantity} {sample.unit} ({percentage:.1f}% от начального количества). "
            f"Рекомендуется рассмотреть вопрос о пополнении запаса или пересмотре "
            f"необходимости хранения данного образца."
        )
        
        return message
    
    def generate_storage_recommendation(self, sample: Sample) -> str:
        """Генерация рекомендаций по условиям хранения"""
        
        recommendations = {
            "room_temp": "Хранить при комнатной температуре (18-25C), защищать от прямых солнечных лучей",
            "refrigerated": "Хранить в холодильнике (2-8C), избегать замораживания",
            "frozen": "Хранить в морозильной камере (-18C или ниже), избегать циклов замораживания-оттаивания",
            "freeze_dried": "Хранить в сухом прохладном месте, обеспечить герметичность упаковки",
        }
        
        current_condition = sample.storage_condition.value
        recommendation = recommendations.get(current_condition, "Соблюдать стандартные условия хранения")
        
        message = (
            f"Рекомендации по хранению для образца {sample.registry_number}: "
            f"{recommendation}. "
            f"Последняя проверка: {sample.last_check_date.strftime('%Y-%m-%d') if sample.last_check_date else 'Не проводилась'}. "
            f"Рекомендуется провести проверку условий хранения в ближайшие 7 дней."
        )
        
        return message
    
    def _calculate_test_frequency(self, sample: Sample) -> int:
        """Расчет частоты проверок на основе типа образца"""
        
        condition_frequencies = {
            "room_temp": 30,
            "refrigerated": 60,
            "frozen": 90,
            "freeze_dried": 180,
        }
        
        return condition_frequencies.get(sample.storage_condition.value, 30)
    
    def analyze_sample_trends(self, sample: Sample, withdrawals: list) -> str:
        """Анализ тенденций использования образца"""
        
        if not withdrawals:
            return f"Для образца {sample.registry_number} нет данных об отборах."
        
        total_withdrawn = sum(w.quantity for w in withdrawals)
        avg_withdrawal = total_withdrawn / len(withdrawals)
        
        message = (
            f"Анализ использования образца {sample.registry_number} {sample.name}: "
            f"Всего отобрано: {total_withdrawn} {sample.unit}. "
            f"Средний размер отбора: {avg_withdrawal:.1f} {sample.unit}. "
            f"Количество отборов: {len(withdrawals)}. "
            f"Текущий остаток: {sample.current_quantity} {sample.unit}. "
            f"Прогноз достаточности: {sample.current_quantity / avg_withdrawal:.0f} отборов."
        )
        
        return message
