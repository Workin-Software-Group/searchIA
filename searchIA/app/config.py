from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    groq_api_key: str
    database_url: str = "sqlite:///./searchIA.db"
    supabase_url: str | None = None
    supabase_key: str | None = None

    class Config:
        env_file = ".env"

settings = Settings()