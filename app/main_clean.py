from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi import Request
from pathlib import Path
from app.database import engine, Base
from app.models.sample import Sample, Series, Product
from app.routes import products, series, samples, withdrawals, reminders, ai

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Samplika", description="""
## Система учёта контрольных образцов

**Samplika** - современная система для учёта контрольных образцов регистрационных и стабилизационных серий с AI-напоминаниями, прогнозированием расхода и полной аудиторской трассой.

Основные возможности:
- **Управление продуктами**: Каталог лекарственных средств и контрольных стандартов
- **Учёт серий**: Регистрация партий с датами выпуска и сроками хранения
- **Контрольные образцы**: Детальный учёт образцов с условиями хранения
- **Журнал отборов**: Полная история отборов для анализов
- **AI-напоминания**: Умные уведомления о плановых отборах и истечении срока
- **Прогнозирование**: AI-прогноз расхода материалов
- **Отчёты**: Сводки для инспекций и аудитов
""", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Direct endpoints instead of routers
@app.get("/samples/")
def get_samples(skip: int = 0, limit: int = 100):
    from app.database import SessionLocal
    from sqlalchemy import text
    db = SessionLocal()
    try:
        result = db.execute(text(
            'SELECT id, series_id, sample_number, current_quantity, ' +
            'humidity, light_condition, storage_condition, status ' +
            'FROM samples LIMIT :limit OFFSET :skip'
        ), {"limit": limit, "skip": skip})
        
        samples = []
        for row in result:
            samples.append({
                "id": row[0],
                "series_id": row[1],
                "sample_number": row[2],
                "current_quantity": row[3],
                "humidity": row[4],
                "light_condition": row[5],
                "storage_condition": row[6],
                "status": row[7],
            })
        return samples
    finally:
        db.close()

@app.get("/series/")
def get_series(skip: int = 0, limit: int = 100):
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        series = db.query(Series).offset(skip).limit(limit).all()
        return [{
            "id": s.id,
            "registry_number": s.registry_number,
            "batch_number": s.batch_number,
            "release_date": s.release_date.isoformat() if s.release_date else None,
            "expiration_date": s.expiration_date.isoformat() if s.expiration_date else None,
            "status": s.status.value if s.status else None,
        } for s in series]
    finally:
        db.close()

@app.get("/products/")
def get_products(skip: int = 0, limit: int = 100):
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        products = db.query(Product).offset(skip).limit(limit).all()
        return [{
            "id": p.id,
            "name": p.name,
            "product_type": p.product_type.value if p.product_type else None,
            "manufacturer": p.manufacturer,
            "code": p.code,
        } for p in products]
    finally:
        db.close()

@app.get("/withdrawals/")
def get_all_withdrawals(limit: int = 20):
    from app.database import SessionLocal
    from sqlalchemy import text
    db = SessionLocal()
    try:
        result = db.execute(text(
            'SELECT id, sample_id, quantity, purpose, withdrawal_date, analysis_type, lab_name ' +
            'FROM withdrawals ORDER BY withdrawal_date DESC LIMIT :limit'
        ), {"limit": limit})
        
        withdrawals = []
        for row in result:
            wd_date = row[4]
            withdrawals.append({
                "id": row[0],
                "sample_id": row[1],
                "quantity": row[2],
                "purpose": row[3],
                "withdrawal_date": wd_date.isoformat() if wd_date and hasattr(wd_date, 'isoformat') else str(wd_date) if wd_date else None,
                "analysis_type": row[5],
                "lab_name": row[6],
            })
        return withdrawals
    finally:
        db.close()

@app.get("/withdrawals/statistics")
def get_statistics():
    from app.database import SessionLocal
    from sqlalchemy import text, func
    db = SessionLocal()
    try:
        # Total products
        products_count = db.execute(text('SELECT COUNT(*) FROM products')).fetchone()[0]
        # Total series
        series_count = db.execute(text('SELECT COUNT(*) FROM series')).fetchone()[0]
        # Total samples
        samples_count = db.execute(text('SELECT COUNT(*) FROM samples')).fetchone()[0]
        # Active samples
        active_samples = db.execute(text("SELECT COUNT(*) FROM samples WHERE status = 'ACTIVE'")).fetchone()[0]
        # Depleted samples
        depleted_samples = db.execute(text("SELECT COUNT(*) FROM samples WHERE status = 'DEPLETED'")).fetchone()[0]
        # Total withdrawals
        withdrawals_count = db.execute(text('SELECT COUNT(*) FROM withdrawals')).fetchone()[0]
        # Expiring soon (within 3 months)
        from datetime import datetime, timedelta
        from dateutil.relativedelta import relativedelta
        future_date = (datetime.utcnow() + relativedelta(months=3)).strftime('%Y-%m-%d')
        expiring_soon = db.execute(text(
            f"SELECT COUNT(*) FROM series WHERE expiration_date >= CURRENT_DATE AND expiration_date <= '{future_date}'"
        )).fetchone()[0]
        
        return {
            "total_products": products_count,
            "total_series": series_count,
            "total_samples": samples_count,
            "active_samples": active_samples,
            "expiring_soon": expiring_soon,
            "depleted_samples": depleted_samples,
            "total_withdrawals": withdrawals_count,
        }
    finally:
        db.close()

@app.get("/withdrawals/sample/1")
def get_sample_withdrawals(sample_id: int = 1, limit: int = 10):
    from app.database import SessionLocal
    from sqlalchemy import text
    db = SessionLocal()
    try:
        result = db.execute(text(
            'SELECT id, sample_id, quantity, purpose, withdrawal_date, analysis_type, lab_name ' +
            'FROM withdrawals WHERE sample_id = :sample_id ORDER BY withdrawal_date DESC LIMIT :limit'
        ), {"sample_id": sample_id, "limit": limit})
        
        withdrawals = []
        for row in result:
            withdrawals.append({
                "id": row[0],
                "sample_id": row[1],
                "quantity": row[2],
                "purpose": row[3],
                "withdrawal_date": row[4].isoformat() if row[4] else None,
                "analysis_type": row[5],
                "lab_name": row[6],
            })
        return withdrawals
    finally:
        db.close()

@app.get("/samples/expiring/soon")
def get_expiring_samples():
    from app.database import SessionLocal
    from sqlalchemy import text
    db = SessionLocal()
    try:
        result = db.execute(text(
            """
            SELECT s.id, s.series_id, s.sample_number, s.current_quantity, 
                   s.storage_condition, s.status, ser.expiration_date, ser.batch_number, prod.name
            FROM samples s
            JOIN series ser ON s.series_id = ser.id
            JOIN products prod ON ser.product_id = prod.id
            WHERE date(ser.expiration_date) >= date('now') 
              AND date(ser.expiration_date) <= date('now', '+30 days')
            ORDER BY ser.expiration_date ASC
            LIMIT 20
            """
        ))
        
        samples = []
        for row in result:
            samples.append({
                "id": row[0],
                "series_id": row[1],
                "sample_number": row[2],
                "current_quantity": row[3],
                "storage_condition": row[4],
                "status": row[5],
                "expiration_date": row[6] if row[6] else None,
                "batch_number": row[7],
                "product_name": row[8],
            })
        return samples
    finally:
        db.close()

@app.get("/samples/low-quantity")
def get_low_quantity_samples(threshold: float = 20.0):
    from app.database import SessionLocal
    from sqlalchemy import text
    db = SessionLocal()
    try:
        result = db.execute(text(
            f"""
            SELECT s.id, s.series_id, s.sample_number, s.current_quantity, s.initial_quantity,
                   s.storage_condition, s.status, ser.expiration_date, ser.batch_number, prod.name
            FROM samples s
            JOIN series ser ON s.series_id = ser.id
            JOIN products prod ON ser.product_id = prod.id
            WHERE s.status = 'ACTIVE'
              AND (s.current_quantity * 100.0 / s.initial_quantity) <= {threshold}
            ORDER BY (s.current_quantity * 100.0 / s.initial_quantity) ASC
            LIMIT 20
            """
        ))
        
        samples = []
        for row in result:
            percentage = (row[3] * 100.0 / row[4]) if row[4] > 0 else 0
            samples.append({
                "id": row[0],
                "series_id": row[1],
                "sample_number": row[2],
                "current_quantity": row[3],
                "initial_quantity": row[4],
                "percentage": round(percentage, 1),
                "storage_condition": row[5],
                "status": row[6],
                "expiration_date": row[7] if row[7] else None,
                "batch_number": row[8],
                "product_name": row[9],
            })
        return samples
    finally:
        db.close()

@app.get("/withdrawals/trends")
def get_withdrawal_trends(days: int = 30):
    from app.database import SessionLocal
    from sqlalchemy import text
    from datetime import datetime, timedelta
    db = SessionLocal()
    try:
        # Get withdrawals grouped by day for the last N days
        result = db.execute(text(
            f"""
            SELECT date(withdrawal_date) as day, 
                   COUNT(*) as count,
                   SUM(quantity) as total_quantity
            FROM withdrawals
            WHERE withdrawal_date >= date('now', '-{days} days')
            GROUP BY date(withdrawal_date)
            ORDER BY day ASC
            """
        ))
        
        trends = []
        for row in result:
            trends.append({
                "date": row[0],
                "count": row[1],
                "total_quantity": row[2] or 0,
            })
        
        return {"period_days": days, "data": trends}
    finally:
        db.close()

# Include routers
app.include_router(products.router)
app.include_router(series.router)
app.include_router(samples.router)
app.include_router(withdrawals.router)
app.include_router(reminders.router)
app.include_router(ai.router, prefix="/ai", tags=["AI"])

# Static files
project_root = Path(__file__).parent.parent
static_dir = project_root / "static"

if static_dir.exists():
    from fastapi.staticfiles import StaticFiles
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.get("/")
def root(request: Request):
    index_file = static_dir / "index.html"
    if index_file.exists():
        response = FileResponse(str(index_file))
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    return {"message": "Sample Registry API"}

@app.get("/ai")
def ai_helper(request: Request):
    ai_file = static_dir / "ai.html"
    if ai_file.exists():
        response = FileResponse(str(ai_file))
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    return {"message": "AI Helper not found"}

# No AI router in this version
