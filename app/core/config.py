from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr


class Settings(BaseSettings):
    database_url: SecretStr 
    db_pool_size: int = 5
    db_max_overflow: int = 5
    db_pool_timeout: int = 10

    model_config = SettingsConfigDict(env_file=".env")
    openai_api_key: SecretStr
    openai_model: str = "gpt-4.1-mini"
    openai_timeout: float = 30.0


settings = Settings() # pyright: ignore[reportCallIssue]