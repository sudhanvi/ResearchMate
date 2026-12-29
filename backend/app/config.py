from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "ResearchMate"
    database_url: str = "sqlite:///./researchmate.db"
    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model: str = ""
    llm_timeout_seconds: int = 45
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
