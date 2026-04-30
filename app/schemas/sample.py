from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class ProductTypeEnum(str, Enum):
    pharmaceutical = "pharmaceutical"
    control_standard = "control_standard"
    biological = "biological"
    chemical = "chemical"


class StorageConditionEnum(str, Enum):
    room_temp = "room_temp"
    refrigerated = "refrigerated"
    frozen = "frozen"
    freeze_dried = "freeze_dried"
    liquid_nitrogen = "liquid_nitrogen"


class StorageHumidityEnum(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"
    controlled = "controlled"


class LightConditionEnum(str, Enum):
    dark = "dark"
    indirect = "indirect"
    diffused = "diffused"
    controlled = "controlled"


class WithdrawalPurposeEnum(str, Enum):
    stability_test = "stability_test"
    quality_control = "quality_control"
    certification = "certification"
    audit = "audit"
    research = "research"
    other = "other"


class SampleStatusEnum(str, Enum):
    active = "active"
    depleted = "depleted"
    expired = "expired"
    in_testing = "in_testing"
    reserved = "reserved"


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    product_type: ProductTypeEnum
    description: Optional[str] = None
    code: Optional[str] = Field(None, max_length=50)
    registration_number: Optional[str] = Field(None, max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=200)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    product_type: Optional[ProductTypeEnum] = None
    description: Optional[str] = None
    code: Optional[str] = None
    registration_number: Optional[str] = None
    manufacturer: Optional[str] = None


class ProductResponse(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SeriesBase(BaseModel):
    batch_number: str = Field(..., min_length=1, max_length=100)
    release_date: datetime
    shelf_life_months: int = Field(..., gt=0)
    registry_number: str = Field(..., min_length=1, max_length=50)


class SeriesCreate(SeriesBase):
    product_id: int


class SeriesUpdate(BaseModel):
    batch_number: Optional[str] = None
    release_date: Optional[datetime] = None
    shelf_life_months: Optional[int] = None
    status: Optional[SampleStatusEnum] = None


class SeriesResponse(SeriesBase):
    id: int
    product_id: int
    expiration_date: datetime
    status: SampleStatusEnum
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SampleBase(BaseModel):
    sample_number: str = Field(..., min_length=1, max_length=50)
    container_type: Optional[str] = Field(None, max_length=100)
    container_id: Optional[str] = Field(None, max_length=100)
    initial_quantity: int = Field(..., gt=0)
    unit: str = Field(default="units", max_length=50)
    storage_location: Optional[str] = Field(None, max_length=200)
    storage_zone: Optional[str] = Field(None, max_length=100)
    storage_condition: StorageConditionEnum
    humidity: Optional[StorageHumidityEnum] = None
    light_condition: Optional[LightConditionEnum] = None
    temperature_min: Optional[float] = None
    temperature_max: Optional[float] = None


class SampleCreate(SampleBase):
    series_id: int
    current_quantity: Optional[int] = None


class SampleUpdate(BaseModel):
    container_type: Optional[str] = None
    container_id: Optional[str] = None
    storage_location: Optional[str] = None
    storage_zone: Optional[str] = None
    storage_condition: Optional[StorageConditionEnum] = None
    humidity: Optional[StorageHumidityEnum] = None
    light_condition: Optional[LightConditionEnum] = None
    temperature_min: Optional[float] = None
    temperature_max: Optional[float] = None
    current_quantity: Optional[int] = None
    status: Optional[SampleStatusEnum] = None


class SampleResponse(BaseModel):
    id: int
    series_id: int
    sample_number: str
    container_type: Optional[str] = None
    container_id: Optional[str] = None
    initial_quantity: int
    current_quantity: int
    unit: str
    storage_location: Optional[str] = None
    storage_zone: Optional[str] = None
    storage_condition: str
    humidity: Optional[str] = None
    light_condition: Optional[str] = None
    temperature_min: Optional[float] = None
    temperature_max: Optional[float] = None
    status: str
    last_check_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WithdrawalBase(BaseModel):
    quantity: int = Field(..., gt=0)
    purpose: WithdrawalPurposeEnum
    purpose_description: Optional[str] = Field(None, max_length=500)
    analysis_type: Optional[str] = Field(None, max_length=200)
    analysis_number: Optional[str] = Field(None, max_length=100)
    lab_name: Optional[str] = Field(None, max_length=200)
    requested_by: Optional[str] = Field(None, max_length=200)
    approved_by: Optional[str] = Field(None, max_length=200)
    performed_by: Optional[str] = Field(None, max_length=200)
    result_status: Optional[str] = Field(None, max_length=50)
    notes: Optional[str] = None


class WithdrawalCreate(WithdrawalBase):
    sample_id: int


class WithdrawalResponse(WithdrawalBase):
    id: int
    sample_id: int
    series_id: int
    withdrawal_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class StorageHistoryCreate(BaseModel):
    sample_id: int
    storage_condition: Optional[StorageConditionEnum] = None
    storage_location: Optional[str] = Field(None, max_length=200)
    storage_zone: Optional[str] = Field(None, max_length=100)
    humidity: Optional[StorageHumidityEnum] = None
    light_condition: Optional[LightConditionEnum] = None
    reason: Optional[str] = Field(None, max_length=500)
    changed_by: Optional[str] = Field(None, max_length=200)


class StorageHistoryResponse(StorageHistoryCreate):
    id: int
    change_date: datetime

    class Config:
        from_attributes = True


class ConditionMonitoringCreate(BaseModel):
    sample_id: int
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    light_exposure: Optional[str] = Field(None, max_length=100)
    condition_status: Optional[str] = Field(None, max_length=50)
    deviations: Optional[str] = None
    checked_by: Optional[str] = Field(None, max_length=200)


class ConditionMonitoringResponse(ConditionMonitoringCreate):
    id: int
    monitoring_date: datetime

    class Config:
        from_attributes = True


class ReminderCreate(BaseModel):
    sample_id: Optional[int] = None
    series_id: Optional[int] = None
    reminder_type: str
    scheduled_date: datetime
    priority: str = "normal"
    message: Optional[str] = None
    ai_generated: bool = False
    ai_analysis: Optional[str] = None


class ReminderResponse(BaseModel):
    id: int
    sample_id: Optional[int] = None
    series_id: Optional[int] = None
    reminder_type: str
    scheduled_date: datetime
    priority: str
    message: str
    ai_generated: bool
    ai_analysis: Optional[str] = None
    is_sent: str
    created_at: datetime
    updated_at: datetime
    sent_at: Optional[datetime] = None
    dismissed_at: Optional[datetime] = None
    dismissed_reason: Optional[str] = None

    class Config:
        from_attributes = True


class StatisticsResponse(BaseModel):
    total_products: int
    total_series: int
    total_samples: int
    active_samples: int
    expiring_soon: int
    depleted_samples: int
    total_withdrawals: int


class ConsumptionForecastCreate(BaseModel):
    sample_id: int
    forecast_period_months: int = 12


class ConsumptionForecastResponse(BaseModel):
    id: int
    sample_id: int
    series_id: int
    forecast_date: datetime
    current_quantity: int
    avg_monthly_consumption: float
    projected_depletion_date: Optional[datetime] = None
    depletion_confidence: Optional[float] = None
    forecast_period_months: int
    monthly_breakdown: Optional[str] = None
    assumptions: Optional[str] = None
    notes: Optional[str] = None
    generated_by_ai: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ReportCreate(BaseModel):
    report_type: str
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    filters: Optional[dict] = None


class ReportResponse(BaseModel):
    id: int
    report_type: str
    report_number: str
    generated_date: datetime
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    status: str
    summary: Optional[str] = None
    generated_by: Optional[str] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    file_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
