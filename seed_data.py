from app.database import SessionLocal, Base, engine
from app.utils.seed_data import seed_data

# Create all tables
Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    seed_data()
