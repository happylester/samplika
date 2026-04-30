from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.sample import ReminderCreate, ReminderResponse
from app.services.report_service import ReminderService

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.get("/pending", response_model=List[ReminderResponse])
def get_pending_reminders(db: Session = Depends(get_db)):
    """Получить все ожидающие напоминания"""
    return ReminderService.get_pending_reminders(db)


@router.post("/", response_model=ReminderResponse)
def create_reminder(reminder: ReminderCreate, db: Session = Depends(get_db)):
    """Создать напоминание"""
    return ReminderService.create_reminder(db, reminder)


@router.post("/{reminder_id}/sent")
def mark_reminder_sent(reminder_id: int, db: Session = Depends(get_db)):
    """Отметить напоминание как отправленное"""
    success = ReminderService.mark_reminder_sent(db, reminder_id)
    if not success:
        raise HTTPException(status_code=404, detail="Reminder not found")
    return {"message": "Reminder marked as sent"}
