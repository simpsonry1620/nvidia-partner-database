import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database Configuration
    database_url: str = "postgresql://postgres:postgres@localhost:5432/nvidia_partner_db"
    postgres_db: str = "nvidia_partner_db"
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"  # Default for development
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = True
    
    # Vector Search Configuration
    vector_dimension: int = 1536
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
