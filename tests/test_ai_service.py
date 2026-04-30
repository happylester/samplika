from app.services.ai_service import AIService
from app.models.sample import Sample, StorageCondition, SampleStatus
from datetime import datetime


def test_generate_expiration_reminder():
    ai_service = AIService()
    
    sample = Sample(
        registry_number="TEST-001",
        name="Test Sample",
        storage_condition=StorageCondition.ROOM_TEMP,
        storage_location="Room 101",
        initial_quantity=100,
        current_quantity=50,
        unit="units",
        registration_date=datetime.utcnow(),
        expiration_date=datetime.utcnow().replace(year=datetime.utcnow().year + 1),
        status=SampleStatus.ACTIVE,
    )
    
    message = ai_service.generate_expiration_reminder(sample, 30)
    
    assert "TEST-001" in message
    assert "30" in message
    assert "room_temp" in message


def test_generate_low_quantity_reminder():
    ai_service = AIService()
    
    sample = Sample(
        registry_number="TEST-002",
        name="Low Quantity Sample",
        storage_condition=StorageCondition.REFRIGERATED,
        storage_location="Fridge A",
        initial_quantity=1000,
        current_quantity=50,
        unit="units",
        registration_date=datetime.utcnow(),
        status=SampleStatus.ACTIVE,
    )
    
    message = ai_service.generate_low_quantity_reminder(sample)
    
    assert "TEST-002" in message
    assert "50" in message
    assert "5.0" in message  # 5%


def test_calculate_test_frequency():
    ai_service = AIService()
    
    # Room temp should be 30 days
    sample = Sample(
        registry_number="TEST-003",
        name="Test",
        storage_condition=StorageCondition.ROOM_TEMP,
        storage_location="Room",
        initial_quantity=100,
        current_quantity=100,
        registration_date=datetime.utcnow(),
        status=SampleStatus.ACTIVE,
    )
    
    frequency = ai_service._calculate_test_frequency(sample)
    assert frequency == 30
    
    # Frozen should be 90 days
    sample.storage_condition = StorageCondition.FROZEN
    frequency = ai_service._calculate_test_frequency(sample)
    assert frequency == 90
