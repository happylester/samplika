from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.sample import (
    SeriesCreate, SeriesUpdate, SeriesResponse,
    SampleCreate, SampleUpdate, SampleResponse,
    StorageHistoryCreate, StorageHistoryResponse,
    ConditionMonitoringCreate, ConditionMonitoringResponse
)
from app.services.sample_service import SeriesService, SampleService

router = APIRouter(prefix="/series", tags=["series"])


@router.get("/", response_model=List[SeriesResponse])
def read_series(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    db: Session = Depends(get_db)
):
    return SeriesService.get_series(db, skip, limit, status)


@router.get("/{series_id}", response_model=SeriesResponse)
def read_series_detail(series_id: int, db: Session = Depends(get_db)):
    series = SeriesService.get_series_by_id(db, series_id)
    if not series:
        raise HTTPException(status_code=404, detail="Series not found")
    return series


@router.post("/", response_model=SeriesResponse)
def create_series(series: SeriesCreate, db: Session = Depends(get_db)):
    return SeriesService.create_series(db, series)


@router.put("/{series_id}", response_model=SeriesResponse)
def update_series(
    series_id: int,
    series_update: SeriesUpdate,
    db: Session = Depends(get_db)
):
    series = SeriesService.update_series(db, series_id, series_update)
    if not series:
        raise HTTPException(status_code=404, detail="Series not found")
    return series


@router.get("/{series_id}/samples", response_model=List[SampleResponse])
def read_series_samples(
    series_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return SampleService.get_samples_by_series(db, series_id, skip, limit)


@router.post("/{series_id}/samples", response_model=SampleResponse)
def create_sample(
    series_id: int,
    sample: SampleCreate,
    db: Session = Depends(get_db)
):
    if sample.series_id != series_id:
        raise HTTPException(status_code=400, detail="Series ID mismatch")
    
    return SampleService.create_sample(db, sample)


@router.get("/{series_id}/samples/{sample_id}", response_model=SampleResponse)
def read_sample(
    series_id: int,
    sample_id: int,
    db: Session = Depends(get_db)
):
    sample = SampleService.get_sample(db, sample_id)
    if not sample or sample.series_id != series_id:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample


@router.put("/samples/{sample_id}", response_model=SampleResponse)
def update_sample(
    sample_id: int,
    sample_update: SampleUpdate,
    db: Session = Depends(get_db)
):
    sample = SampleService.update_sample(db, sample_id, sample_update)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample


@router.post("/samples/{sample_id}/storage-history", response_model=StorageHistoryResponse)
def create_storage_history(
    sample_id: int,
    history: StorageHistoryCreate,
    db: Session = Depends(get_db)
):
    return SampleService.create_storage_history(db, sample_id, history)


@router.get("/samples/{sample_id}/storage-history", response_model=List[StorageHistoryResponse])
def read_storage_history(
    sample_id: int,
    db: Session = Depends(get_db)
):
    return SampleService.get_storage_history(db, sample_id)


@router.post("/samples/{sample_id}/monitoring", response_model=ConditionMonitoringResponse)
def create_condition_monitoring(
    sample_id: int,
    monitoring: ConditionMonitoringCreate,
    db: Session = Depends(get_db)
):
    return SampleService.create_condition_monitoring(db, sample_id, monitoring)


@router.get("/samples/{sample_id}/monitoring", response_model=List[ConditionMonitoringResponse])
def read_condition_monitoring(
    sample_id: int,
    db: Session = Depends(get_db)
):
    return SampleService.get_condition_monitoring(db, sample_id)
