from fastapi import FastAPI
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.sample import Sample

app = FastAPI()

@app.get("/test-samples")
def get_samples():
    db = SessionLocal()
    try:
        samples = db.query(Sample).limit(10).all()
        return [{"id": s.id, "number": s.sample_number, "qty": s.current_quantity} for s in samples]
    finally:
        db.close()

@app.get("/test-samples-error")
def get_samples_error():
    db = SessionLocal()
    try:
        samples = db.query(Sample).limit(10).all()
        result = []
        for s in samples:
            result.append({
                "id": s.id,
                "series_id": s.series_id,
                "sample_number": s.sample_number,
                "current_quantity": s.current_quantity,
                "storage_condition": s.storage_condition.value if s.storage_condition else None,
                "status": s.status.value if s.status else None,
            })
        return result
    finally:
        db.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
