from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    db_pool_size: int = 5
    db_max_overflow: int = 5
    db_pool_timeout: int = 10

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings() # pyright: ignore[reportCallIssue]