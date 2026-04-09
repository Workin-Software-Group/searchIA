from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    groq_api_key: str
    database_url: str = "sqlite:///./searchIA.db"

    class Config:
        env_file = ".env"

settings = Settings()