from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    
    report_type = Column(String(50), nullable=False)
    report_number = Column(String(100), unique=True, index=True)
    generated_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    
    status = Column(String(50), default="draft")
    
    content = Column(Text)
    summary = Column(Text)
    
    generated_by = Column(String(200))
    approved_by = Column(String(200))
    approved_at = Column(DateTime)
    
    file_path = Column(String(500))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ConsumptionForecast(Base):
    __tablename__ = "consumption_forecasts"

    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=False)
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False)
    
    forecast_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    current_quantity = Column(Integer, nullable=False)
    avg_monthly_consumption = Column(Float)
    projected_depletion_date = Column(DateTime)
    depletion_confidence = Column(Float)
    
    forecast_period_months = Column(Integer, default=12)
    monthly_breakdown = Column(Text)
    
    assumptions = Column(Text)
    notes = Column(Text)
    
    generated_by_ai = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    sample = relationship("Sample", backref="consumption_forecasts")
    series = relationship("Series", backref="consumption_forecasts")
