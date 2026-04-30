from app.database import SessionLocal
from app.models.sample import Sample
from app.services.sample_service import SampleService

db = SessionLocal()
try:
    print("Testing SampleService.get_samples_simple...")
    samples = SampleService.get_samples_simple(db, 0, 10)
    print(f"Found {len(samples)} samples")
    
    for s in samples[:3]:
        print(f"\nSample {s.id}:")
        print(f"  sample_number: {s.sample_number}")
        print(f"  storage_condition: {s.storage_condition.value if s.storage_condition else None}")
        print(f"  status: {s.status.value if s.status else None}")
        
        # Try full conversion
        result = {
            "id": s.id,
            "series_id": s.series_id,
            "sample_number": s.sample_number,
            "current_quantity": s.current_quantity,
            "storage_condition": s.storage_condition.value if s.storage_condition else None,
            "status": s.status.value if s.status else None,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        }
        print(f"  Converted OK: {result}")
        
    print("\n✓ All tests passed!")
except Exception as e:
    import traceback
    print(f"\n✗ Error: {e}")
    traceback.print_exc()
finally:
    db.close()
