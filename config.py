from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    GROQ_MODEL: str
    GROQ_API_KEY: str
    GROQ_BASE_URL: str
    LINKEDIN_ACCESS_TOKEN: str
    LINKEDIN_PERSON_ID: str

    LOG_LEVEL: str
@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()

 
