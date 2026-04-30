from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    secret_key: str = "dev-only-insecure-key-change-me"
    admin_pin: str = "1234"
    db_url: str = "sqlite:///./library.db"
    session_max_age_seconds: int = 60 * 60 * 24 * 30  # 30 days
    failed_attempt_limit: int = 5
    lockout_minutes: int = 5
    loan_period_days: int = 30

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
