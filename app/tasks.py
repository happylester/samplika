from celery import Celery
from app.config import settings
from app.database import SessionLocal
from app.services.sample_service import ReminderService, SampleService
from app.services.ai_service import AIService
from datetime import datetime

celery_app = Celery(
    "worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
)


@celery_app.task
def send_reminder_task(reminder_id: int):
    """Фоновая задача для отправки напоминания"""
    db = SessionLocal()
    try:
        reminder = ReminderService.get_reminder_by_id(db, reminder_id)
        if not reminder:
            return {"status": "error", "message": "Reminder not found"}
        
        # Здесь можно добавить логику отправки (email, SMS, и т.д.)
        # Для демонстрации просто генерируем AI-сообщение
        ai_service = AIService()
        sample = SampleService.get_sample(db, reminder.sample_id)
        
        if sample:
            days_remaining = (sample.expiration_date - datetime.utcnow()).days if sample.expiration_date else None
            
            if reminder.reminder_type == "expiration" and days_remaining:
                message = ai_service.generate_expiration_reminder(sample, days_remaining)
            elif reminder.reminder_type == "scheduled_test":
                message = ai_service.generate_scheduled_test_reminder(sample)
            else:
                message = reminder.message
            
            # Отправляем сообщение (здесь можно интегрировать с email/SMS)
            print(f"REMINDER: {message}")
            
            # Помечаем как отправленное
            ReminderService.mark_reminder_sent(db, reminder_id)
            
            return {"status": "success", "message": message}
        
        return {"status": "error", "message": "Sample not found"}
    
    finally:
        db.close()


@celery_app.task
def check_expiring_samples():
    """Периодическая задача для проверки истекающих образцов"""
    db = SessionLocal()
    try:
        expiring_samples = SampleService.get_expiring_samples(db, days=30)
        ai_service = AIService()
        
        created_reminders = []
        
        for sample in expiring_samples:
            if sample.expiration_date:
                days_remaining = (sample.expiration_date - datetime.utcnow()).days
                
                if days_remaining > 0:
                    # Создаем AI-напоминание
                    message = ai_service.generate_expiration_reminder(sample, days_remaining)
                    
                    reminder = ReminderService.create_reminder(
                        db,
                        ReminderCreate(
                            sample_id=sample.id,
                            reminder_type="expiration",
                            scheduled_date=datetime.utcnow(),
                            message=message,
                            ai_generated=True,
                        )
                    )
                    
                    created_reminders.append({
                        "sample_id": sample.id,
                        "reminder_id": reminder.id,
                        "days_remaining": days_remaining,
                    })
        
        return {
            "status": "success",
            "expiring_samples_count": len(expiring_samples),
            "reminders_created": created_reminders,
        }
    
    finally:
        db.close()


@celery_app.task
def check_low_quantity_samples():
    """Проверка образцов с низким остатком"""
    db = SessionLocal()
    try:
        all_samples = SampleService.get_samples(db, limit=1000)
        ai_service = AIService()
        
        low_quantity_samples = []
        
        for sample in all_samples:
            if sample.status.value == "active":
                percentage = (sample.current_quantity / sample.initial_quantity) * 100
                
                if percentage < 20:
                    message = ai_service.generate_low_quantity_reminder(sample)
                    
                    reminder = ReminderService.create_reminder(
                        db,
                        ReminderCreate(
                            sample_id=sample.id,
                            reminder_type="low_quantity",
                            scheduled_date=datetime.utcnow(),
                            message=message,
                            ai_generated=True,
                        )
                    )
                    
                    low_quantity_samples.append({
                        "sample_id": sample.id,
                        "registry_number": sample.registry_number,
                        "percentage": percentage,
                        "reminder_id": reminder.id,
                    })
        
        return {
            "status": "success",
            "low_quantity_count": len(low_quantity_samples),
            "samples": low_quantity_samples,
        }
    
    finally:
        db.close()
