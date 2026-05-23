from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    llm_provider: str = "openai"

    openai_api_key: str | None = None
    openai_model: str = "gpt-5.2"

    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"

    telegram_bot_token: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
