from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./route_optimizer.db"
    LOG_DIR: str = "/var/log/network-route-optimizer"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
