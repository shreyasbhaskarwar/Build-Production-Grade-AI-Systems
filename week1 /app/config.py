from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "acme-enterprise-ai"
    app_env: str = "dev"
    log_level: str = "INFO"

    artifacts_dir: str = "artifacts"
    model_version: str = "model_v1"

    llm_provider: str = "mock"
    llm_model: str = "mock-gpt"
    openai_api_key: str | None = None
    llm_timeout_seconds: float = 10.0
    llm_max_retries: int = 2


settings = Settings()
