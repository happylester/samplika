from app.database import SessionLocal
from sqlalchemy import text

db = SessionLocal()
try:
    result = db.execute(text("SELECT date('now'), date('now', '+30 days')")).fetchone()
    print('SQLite dates:', result)
    
    query = """
        SELECT s.id, s.sample_number, ser.expiration_date, ser.batch_number, prod.name
        FROM samples s
        JOIN series ser ON s.series_id = ser.id
        JOIN products prod ON ser.product_id = prod.id
        WHERE date(ser.expiration_date) >= date('now') 
          AND date(ser.expiration_date) <= date('now', '+30 days')
        LIMIT 5
    """
    result = db.execute(text(query)).fetchall()
    print('Expiring samples:', len(result))
    for r in result:
        print(' ', r)
except Exception as e:
    print('Error:', e)
finally:
    db.close()
