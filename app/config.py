from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Sample Registry"
    DATABASE_URL: str = "postgresql://user:password@localhost/sample_registry"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # AI settings
    AI_API_KEY: str = ""
    AI_MODEL: str = "gpt-4"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"


settings = Settings()
