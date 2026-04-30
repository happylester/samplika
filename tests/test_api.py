from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base
from app.config import settings

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Sample Registry"


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_sample():
    response = client.post(
        "/samples/",
        json={
            "registry_number": "TEST-001",
            "name": "Test Sample",
            "storage_condition": "room_temp",
            "initial_quantity": 100,
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["registry_number"] == "TEST-001"
    assert data["current_quantity"] == 100
    assert data["status"] == "active"


def test_get_samples():
    response = client.get("/samples/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_statistics():
    response = client.get("/samples/statistics")
    assert response.status_code == 200
    data = response.json()
    assert "total_samples" in data
    assert "active_samples" in data
