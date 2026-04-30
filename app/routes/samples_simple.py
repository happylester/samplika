from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.database import get_db
from app.services.sample_service import SampleService

router = APIRouter(prefix="/samples", tags=["samples"])


@router.get("/")
def read_samples(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список образцов"""
    samples = db.query(Sample).limit(limit).offset(skip).all()
    return [{"id": s.id, "sample_number": s.sample_number, "quantity": s.current_quantity} for s in samples]


@router.get("/{sample_id}")
def read_sample(sample_id: int, db: Session = Depends(get_db)):
    """Получить информацию об образце"""
    sample = SampleService.get_sample(db, sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    
    return {
        "id": sample.id,
        "series_id": sample.series_id,
        "sample_number": sample.sample_number,
        "current_quantity": sample.current_quantity,
        "status": sample.status.value if sample.status else None,
    }
