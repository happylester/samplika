import os
import httpx
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
import ssl

# Disable SSL verification for local development
ssl._create_default_https_context = ssl._create_unverified_context

from app.models.sample import Sample, Series, Withdrawal
from app.database import get_db
from app.config import settings
from sqlalchemy.orm import Session


class AIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None


class AIServiceOpenRouter:
    """AI сервис на базе OpenRouter API"""
    
    def __init__(self):
        self.api_key = settings.AI_API_KEY
        self.model = settings.AI_MODEL
        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": "Samplika",
            "X-Request-Id": "samplika-ai-request"
        }
    
    def _call_ai(self, prompt: str, system_prompt: str = None) -> str:
        """Вызов AI модели через OpenRouter (synchronous)"""
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        try:
            import httpx
            # Use synchronous client
            with httpx.Client(timeout=30.0, verify=False) as client:
                response = client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json=payload
                )
                print(f"OpenRouter API Status: {response.status_code}")
                print(f"OpenRouter API Response: {response.text[:200]}")
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]
        except Exception as e:
            return f"Ошибка AI: {str(e)}"
    
    def get_redistribution_recommendations(
        self, 
        samples: List[Sample],
        locations: List[str]
    ) -> AIResponse:
        """Рекомендации по перераспределению образцов между площадками при дефиците"""
        
        if not samples:
            return AIResponse(
                success=False,
                message="Нет данных об образцах для анализа"
            )
        
        # Подготовить данные об образцах
        samples_data = []
        for s in samples[:20]:  # Ограничим количество для экономии токенов
            samples_data.append({
                "id": s.id,
                "sample_number": s.sample_number,
                "current_quantity": s.current_quantity,
                "initial_quantity": s.initial_quantity,
                "unit": s.unit,
                "status": s.status.value,
                "storage_location": s.storage_location,
                "expiration_date": str(s.series.expiration_date) if hasattr(s, 'series') and s.series else "N/A"
            })
        
        prompt = f"""Анализ данных образцов:
{str(samples_data)}

Задание:
1. Выявите образцы с низким остатком (менее 30% от начального)
2. Определите, какие площадки имеют избыток образцов
3. Предложите оптимальное перераспределение между площадками: {', '.join(locations)}
4. Укажите приоритетность перемещения (критический, высокий, средний)

Формат ответа:
- Список образцов для перераспределения
- Откуда и куда переместить
- Количество для перемещения
- Обоснование решения
- Приоритет"""
        
        response = self._call_ai(
            prompt,
            "Ты - эксперт по управлению лабораторными образцами. Дай четкие, практические рекомендации по перераспределению образцов между площадками."
        )
        
        return AIResponse(
            success=True,
            message="Рекомендации по перераспределению сгенерированы",
            data={"recommendations": response}
        )
    
    def get_shelf_life_discrepancies(
        self,
        series: List[Series]
    ) -> AIResponse:
        """Выявление расхождений между фактическими и регламентными сроками хранения"""
        
        if not series:
            return AIResponse(
                success=False,
                message="Нет данных о сериях для анализа"
            )
        
        series_data = []
        now = datetime.utcnow()
        for s in series[:20]:
            days_remaining = (s.expiration_date - now).days if s.expiration_date else 0
            series_data.append({
                "id": s.id,
                "batch_number": s.batch_number,
                "registry_number": s.registry_number,
                "release_date": str(s.release_date),
                "expiration_date": str(s.expiration_date),
                "shelf_life_months": s.shelf_life_months,
                "days_remaining": days_remaining,
                "status": s.status.value,
                "product_name": s.product.name if hasattr(s, 'product') else "Unknown"
            })
        
        prompt = f"""Анализ сроков хранения серий:
{str(series_data)}

Задание:
1. Рассчитайте фактическую длительность хранения для каждой серии
2. Сравните с регламентным сроком (shelf_life_months)
3. Выявите расхождения (если фактический срок значительно отличается от регламентного)
4. Определите серии с истекающим сроком (менее 30 дней)
5. Предложите действия для каждой проблемной серии

Формат ответа:
- Список серий с расхождениями
- Фактический срок vs регламентный
- Дней до истечения
- Рекомендации по действиям"""
        
        response = self._call_ai(
            prompt,
            "Ты - эксперт по контролю качества и срокам хранения. Выявляй расхождения между фактическими и регламентными сроками хранения."
        )
        
        return AIResponse(
            success=True,
            message="Анализ сроков хранения выполнен",
            data={"discrepancies": response}
        )
    
    def generate_sampling_protocol(
        self,
        sample: Sample,
        purpose: str = "стандартный контроль качества"
    ) -> AIResponse:
        """Генерация текста процедуры отбора для протокола"""
        
        if not sample:
            return AIResponse(
                success=False,
                message="Нет данных об образце"
            )
        
        sample_info = {
            "sample_number": sample.sample_number,
            "current_quantity": sample.current_quantity,
            "unit": sample.unit,
            "storage_location": sample.storage_location,
            "storage_condition": sample.storage_condition.value,
            "status": sample.status.value,
            "series_batch": sample.series.batch_number if hasattr(sample, 'series') and sample.series else "N/A",
            "product_name": sample.series.product.name if hasattr(sample, 'series') and sample.series and hasattr(sample.series, 'product') else "N/A"
        }
        
        prompt = f"""Данные образца:
{str(sample_info)}

Цель отбора: {purpose}

Задание:
Сгенерируй подробную процедуру отбора для протокола, включая:
1. Подготовку к отбору (оборудование, условия, безопасность)
2. Пошаговую процедуру отбора
3. Объем отбора (рекомендуемое количество)
4. Условия упаковки и транспортировки
5. Требования к документированию
6. Особые указания для данного типа образца

Формат: официальный протокол, готовый к использованию."""
        
        response = self._call_ai(
            prompt,
            "Ты - эксперт по лабораторным процедурам. Генерируй подробные, профессиональные протоколы отбора образцов."
        )
        
        return AIResponse(
            success=True,
            message="Протокол отбора сгенерирован",
            data={"protocol": response}
        )
    
    def get_depletion_risk_assessment(
        self,
        sample: Sample,
        withdrawals: List[Withdrawal]
    ) -> AIResponse:
        """Предупреждения о риске исчерпания образца до завершения программы стабильности"""
        
        if not sample:
            return AIResponse(
                success=False,
                message="Нет данных об образце"
            )
        
        # Анализ истории отборов
        withdrawal_data = []
        if withdrawals:
            for w in withdrawals[:10]:
                withdrawal_data.append({
                    "date": str(w.withdrawal_date),
                    "quantity": w.quantity,
                    "purpose": w.purpose.value if hasattr(w, 'purpose') else "Unknown"
                })
        
        sample_info = {
            "sample_number": sample.sample_number,
            "current_quantity": sample.current_quantity,
            "initial_quantity": sample.initial_quantity,
            "unit": sample.unit,
            "expiration_date": str(sample.series.expiration_date) if hasattr(sample, 'series') and sample.series else "N/A",
            "status": sample.status.value,
            "withdrawals": withdrawal_data
        }
        
        prompt = f"""Данные образца и истории отборов:
{str(sample_info)}

Задание:
1. Рассчитайте средний расход образца в месяц
2. Оцените, сколько осталось месяцев до истечения срока
3. Прогнозируйте, достаточно ли остатка для завершения программы стабильности
4. Определите риск исчерпания (высокий, средний, низкий)
5. Предложите рекомендации по управлению остатком

Формат ответа:
- Текущий остаток и начальное количество
- Средний месячный расход
- Дней/месяцев до истечения
- Прогноз достаточности
- Уровень риска
- Рекомендации"""
        
        response = self._call_ai(
            prompt,
            "Ты - эксперт по управлению запасами лабораторных образцов. Оценивай риск исчерпания и давай практические рекомендации."
        )
        
        return AIResponse(
            success=True,
            message="Оценка риска исчерпания выполнена",
            data={"risk_assessment": response}
        )


# Глобальный экземпляр сервиса
ai_service = AIServiceOpenRouter()
