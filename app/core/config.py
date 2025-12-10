"""Application configuration using environment variables."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database configuration
    DATABASE_URL: str
    
    # Application settings
    PROJECT_NAME: str = "WebNotify Backend"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = False
    
    # Database pool settings
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 3600
    
    # JWT Authentication settings
    SECRET_KEY: str = "your-secret-key-change-in-production"  # Should be set via environment variable
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Email configuration
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_USE_TLS: bool = True
    EMAIL_FROM: Optional[str] = None
    EMAIL_FROM_NAME: str = "WebNotify"
    
    # Email verification settings
    VERIFICATION_TOKEN_EXPIRE_MINUTES: int = 20  # 20 minutes default
    FRONTEND_URL: str = "http://localhost:3000"  # Frontend URL for verification links
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

