from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DB_URL: str
    DB_ECHO: bool
    JWT_SECRET: str
    JWT_ALG: str
    ACCESS_TTL_MIN: int
    REFRESH_TTL_DAYS: int

    DB_POOL_SIZE: int
    DB_MAX_OVERFLOW: int
    DB_POOL_TIMEOUT: int

    model_config = {"env_file": ".env", "extra": "ignore"}

settings = Settings()