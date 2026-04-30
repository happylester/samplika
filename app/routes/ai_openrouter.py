"""AI routes for Samplika with OpenRouter integration"""

from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.ai_service_openrouter import ai_service, AIResponse

router = APIRouter(prefix="/ai", tags=["AI"])


class ProtocolGenerateRequest(BaseModel):
    sample_id: int
    purpose: str
    analysis_type: str
    additional_info: Optional[str] = None


@router.get("/redistribution")
async def get_redistribution(
    location: str = Query(None, description="Фильтр по локации")
):
    """Получить рекомендации по перераспределению образцов между площадками при дефиците."""
    try:
        from app.models.sample import Sample
        
        # Получить все образцы из БД
        db = next(get_db())
        samples = db.query(Sample).all()
        
        # Получить локации
        locations = list(set([s.storage_location for s in samples if s.storage_location]))
        if location:
            locations = [location]
        
        result = await ai_service.get_redistribution_recommendations(samples, locations)
        return result.dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/shelf-life/discrepancies")
async def get_shelf_life_discrepancies(
    db: Session = Depends(get_db)
):
    """Выявить расхождения между фактическими и регламентными сроками хранения."""
    try:
        from app.models.sample import Series
        
        series = db.query(Series).all()
        result = await ai_service.get_shelf_life_discrepancies(series)
        return result.dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/protocol/generate")
async def generate_protocol(
    request: ProtocolGenerateRequest,
    db: Session = Depends(get_db)
):
    """Сгенерировать текст процедуры отбора для протокола."""
    try:
        from app.models.sample import Sample
        
        sample = db.query(Sample).filter(Sample.id == request.sample_id).first()
        if not sample:
            raise HTTPException(status_code=404, detail=f"Sample with id {request.sample_id} not found")
        
        result = await ai_service.generate_sampling_protocol(
            sample,
            purpose=request.purpose
        )
        return result.dict()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/depletion-risk/{sample_id}")
async def get_depletion_risk(
    sample_id: int,
    program_end_date: str = Query(None, description="Дата окончания программы"),
    db: Session = Depends(get_db)
):
    """Получить оценку риска исчерпания образца до завершения программы стабильности."""
    try:
        from app.models.sample import Sample, Withdrawal
        
        sample = db.query(Sample).filter(Sample.id == sample_id).first()
        if not sample:
            return AIResponse(
                success=False,
                message=f"Sample with id {sample_id} not found",
                data={"recommended_action": "Sample not found"}
            ).dict()
        
        withdrawals = db.query(Withdrawal).filter(
            Withdrawal.sample_id == sample_id
        ).order_by(Withdrawal.withdrawal_date.desc()).limit(20).all()
        
        result = await ai_service.get_depletion_risk_assessment(sample, withdrawals)
        return result.dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/depletion-risk/all")
async def get_depletion_risk_all(
    program_end_date: str = Query(None, description="Дата окончания программы"),
    db: Session = Depends(get_db)
):
    """Получить оценку риска исчерпания для всех активных образцов."""
    try:
        from app.models.sample import Sample, Withdrawal
        
        samples = db.query(Sample).filter(
            Sample.status.not_in(["DEPLETED", "DISPOSED"])
        ).all()
        
        results = []
        for sample in samples:
            withdrawals = db.query(Withdrawal).filter(
                Withdrawal.sample_id == sample.id
            ).order_by(Withdrawal.withdrawal_date.desc()).limit(20).all()
            
            result = await ai_service.get_depletion_risk_assessment(sample, withdrawals)
            if result.success:
                results.append(result.dict())
        
        # Сортировка по уровню риска
        risk_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "unknown": 4}
        results.sort(key=lambda x: risk_order.get(x.get("data", {}).get("risk_level", "unknown"), 5))
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
