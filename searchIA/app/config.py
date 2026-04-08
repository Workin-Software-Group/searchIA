import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./searchIA.db"
    
    # Google Gemini
    GOOGLE_API_KEY: str
    
    # OpenAI (opcional)
    OPENAI_API_KEY: str | None = None

    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        extra = "ignore"


# Instância global
settings = Settings()