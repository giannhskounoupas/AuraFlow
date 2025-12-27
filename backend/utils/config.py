"""
Configuration Management
"""
from pydantic_settings import BaseSettings
from pydantic import field_validator, model_validator
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000"
    ]
    
    # Database
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "auraflow"
    POSTGRES_PASSWORD: str = "auraflow"
    POSTGRES_DB: str = "auraflow"
    DATABASE_URL: str = ""
    
    # InfluxDB
    INFLUXDB_URL: str = "http://localhost:8086"
    INFLUXDB_TOKEN: str = ""
    INFLUXDB_ORG: str = "auraflow"
    INFLUXDB_BUCKET: str = "traffic_data"
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = ""
    REDIS_DB: int = 0
    
    # gRPC
    GRPC_HOST: str = "0.0.0.0"
    GRPC_PORT: int = 50051
    
    # Security
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Computer Vision
    YOLO_MODEL_PATH: str = "models/yolov8n.pt"
    CONFIDENCE_THRESHOLD: float = 0.5
    DETECTION_FPS: int = 10  # Process every Nth frame
    
    # Traffic Control
    MIN_GREEN_TIME: int = 5  # seconds
    MAX_GREEN_TIME: int = 90  # seconds
    YELLOW_TIME: int = 3  # seconds
    ACTION_LOOP_LATENCY_MS: int = 500  # Maximum allowed latency
    
    # GDPR Compliance
    BLUR_FACES: bool = True
    BLUR_LICENSE_PLATES: bool = True
    VIDEO_RETENTION_HOURS: int = 24
    
    # External APIs
    GOOGLE_MAPS_API_KEY: str = ""
    WEATHER_API_KEY: str = ""
    
    @model_validator(mode='after')
    def generate_database_url(self):
        """Generate database URL if not provided"""
        if not self.DATABASE_URL:
            self.DATABASE_URL = (
                f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
                f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
            )
        return self
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()

