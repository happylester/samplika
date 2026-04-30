from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
import enum
from app.database import Base


class ProductType(enum.Enum):
    PHARMACEUTICAL = "pharmaceutical"
    CONTROL_STANDARD = "control_standard"
    BIOLOGICAL = "biological"
    CHEMICAL = "chemical"


class StorageCondition(enum.Enum):
    ROOM_TEMP = "room_temp"
    REFRIGERATED = "refrigerated"
    FROZEN = "frozen"
    FREEZE_DRIED = "freeze_dried"
    LIQUID_NITROGEN = "liquid_nitrogen"


class StorageHumidity(enum.Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CONTROLLED = "controlled"


class LightCondition(enum.Enum):
    DARK = "dark"
    INDIRECT = "indirect"
    DIFFUSED = "diffused"
    CONTROLLED = "controlled"


class WithdrawalPurpose(enum.Enum):
    STABILITY_TEST = "stability_test"
    QUALITY_CONTROL = "quality_control"
    CERTIFICATION = "certification"
    AUDIT = "audit"
    RESEARCH = "research"
    OTHER = "other"


class SampleStatus(enum.Enum):
    ACTIVE = "active"
    DEPLETED = "depleted"
    EXPIRED = "expired"
    IN_TESTING = "in_testing"
    RESERVED = "reserved"


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    product_type = Column(Enum(ProductType), nullable=False)
    description = Column(Text)
    code = Column(String(50), unique=True, index=True)
    
    # Regulatory info
    registration_number = Column(String(100))
    manufacturer = Column(String(200))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    series = relationship("Series", back_populates="product")


class Series(Base):
    __tablename__ = "series"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    
    # Series info
    batch_number = Column(String(100), nullable=False)
    release_date = Column(DateTime, nullable=False)
    registry_number = Column(String(50), unique=True, index=True, nullable=False)
    
    # Shelf life policy
    shelf_life_months = Column(Integer, nullable=False)
    expiration_date = Column(DateTime, nullable=False)
    
    # Status
    status = Column(Enum(SampleStatus), default=SampleStatus.ACTIVE)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    product = relationship("Product", back_populates="series")
    samples = relationship("Sample", back_populates="series")
    withdrawals = relationship("Withdrawal", back_populates="series")


class Sample(Base):
    __tablename__ = "samples"

    id = Column(Integer, primary_key=True, index=True)
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False)
    
    # Sample info
    sample_number = Column(String(50), nullable=False)
    container_type = Column(String(100))
    container_id = Column(String(100))
    
    # Quantities
    initial_quantity = Column(Integer, nullable=False)
    current_quantity = Column(Integer, nullable=False)
    unit = Column(String(50), default="units")
    
    # Storage location
    storage_location = Column(String(200))
    storage_zone = Column(String(100))
    
    # Storage conditions
    storage_condition = Column(Enum(StorageCondition), nullable=False)
    humidity = Column(Enum(StorageHumidity))
    light_condition = Column(Enum(LightCondition))
    temperature_min = Column(Float)
    temperature_max = Column(Float)
    
    # Status
    status = Column(Enum(SampleStatus), default=SampleStatus.ACTIVE)
    last_check_date = Column(DateTime)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    series = relationship("Series", back_populates="samples")
    withdrawals = relationship("Withdrawal", back_populates="sample")
    storage_history = relationship("StorageHistory", back_populates="sample")
    condition_monitoring = relationship("ConditionMonitoring", back_populates="sample")


class Withdrawal(Base):
    __tablename__ = "withdrawals"

    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=False)
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False)
    
    # Withdrawal info
    quantity = Column(Integer, nullable=False)
    withdrawal_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    purpose = Column(Enum(WithdrawalPurpose), nullable=False)
    purpose_description = Column(String(500))
    
    # Analysis info
    analysis_type = Column(String(200))
    analysis_number = Column(String(100))
    lab_name = Column(String(200))
    
    # Personnel
    requested_by = Column(String(200))
    approved_by = Column(String(200))
    performed_by = Column(String(200))
    
    # Results
    result_status = Column(String(50))
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    sample = relationship("Sample", back_populates="withdrawals")
    series = relationship("Series", back_populates="withdrawals")


class StorageHistory(Base):
    __tablename__ = "storage_history"

    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=False)
    
    storage_condition = Column(Enum(StorageCondition))
    storage_location = Column(String(200))
    storage_zone = Column(String(100))
    humidity = Column(Enum(StorageHumidity))
    light_condition = Column(Enum(LightCondition))
    
    change_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    reason = Column(String(500))
    changed_by = Column(String(200))
    
    sample = relationship("Sample", back_populates="storage_history")


class ConditionMonitoring(Base):
    __tablename__ = "condition_monitoring"

    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=False)
    
    monitoring_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    temperature = Column(Float)
    humidity = Column(Float)
    light_exposure = Column(String(100))
    
    condition_status = Column(String(50))
    deviations = Column(Text)
    checked_by = Column(String(200))
    
    sample = relationship("Sample", back_populates="condition_monitoring")


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=False)
    series_id = Column(Integer, ForeignKey("series.id"))
    
    reminder_type = Column(String(50), nullable=False)
    scheduled_date = Column(DateTime, nullable=False)
    priority = Column(String(20), default="normal")
    
    message = Column(Text)
    ai_generated = Column(Boolean, default=False)
    ai_analysis = Column(Text)
    
    is_sent = Column(String(10), default="pending")
    sent_at = Column(DateTime)
    dismissed_at = Column(DateTime)
    dismissed_reason = Column(String(500))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    sample = relationship("Sample", backref="reminders")
    series = relationship("Series", backref="reminders")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True)
    
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=False)
    action = Column(String(50), nullable=False)
    
    old_values = Column(Text)
    new_values = Column(Text)
    
    changed_by = Column(String(200))
    change_reason = Column(String(500))
    changed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    ip_address = Column(String(50))
    user_agent = Column(String(200))
