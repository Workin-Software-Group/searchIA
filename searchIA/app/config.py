from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    groq_api_key: str
    backend_api_url: str = "http://localhost:8000/api/v1"
    backend_api_key: str | None = None

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
