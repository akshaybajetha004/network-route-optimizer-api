from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./route_optimizer.db"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
