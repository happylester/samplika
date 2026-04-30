from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.schemas.sample import (
    SampleCreate, SampleUpdate, SampleResponse,
    StatisticsResponse,
    StorageConditionEnum, SampleStatusEnum
)
from app.models.sample import StorageCondition, SampleStatus
from app.services.sample_service import SampleService

router = APIRouter(prefix="/samples", tags=["samples"])


@router.get("/", response_model=List[SampleResponse])
def read_samples(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    storage_condition: Optional[StorageConditionEnum] = None,
    status: Optional[SampleStatusEnum] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Получить список образцов с фильтрами"""
    samples = SampleService.get_samples(
        db,
        skip=skip,
        limit=limit,
        storage_condition=StorageCondition(storage_condition.value) if storage_condition and hasattr(storage_condition, 'value') else None,
        status=SampleStatus(status.value) if status and hasattr(status, 'value') else None,
        search=search
    )
    return samples


@router.get("/{sample_id}", response_model=SampleResponse)
def read_sample(sample_id: int, db: Session = Depends(get_db)):
    """Получить информацию об образце"""
    sample = SampleService.get_sample(db, sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample


@router.post("/", response_model=SampleResponse)
def create_sample(sample: SampleCreate, db: Session = Depends(get_db)):
    """Создать новый образец"""
    return SampleService.create_sample(db, sample)


@router.put("/{sample_id}", response_model=SampleResponse)
def update_sample(
    sample_id: int,
    sample_update: SampleUpdate,
    db: Session = Depends(get_db)
):
    """Обновить информацию об образце"""
    sample = SampleService.update_sample(db, sample_id, sample_update)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample


@router.delete("/{sample_id}")
def delete_sample(sample_id: int, db: Session = Depends(get_db)):
    """Удалить образец"""
    success = SampleService.delete_sample(db, sample_id)
    if not success:
        raise HTTPException(status_code=404, detail="Sample not found")
    return {"message": "Sample deleted successfully"}


@router.get("/expiring/soon", response_model=List[SampleResponse])
def read_expiring_samples(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Получить образцы, истекающие в ближайшие N дней"""
    return SampleService.get_expiring_samples(db, days)


@router.get("/statistics", response_model=StatisticsResponse)
def read_statistics(db: Session = Depends(get_db)):
    """Получить статистику по образцам"""
    return SampleService.get_statistics(db)
