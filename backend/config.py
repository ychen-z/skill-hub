from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置，从 .env 文件读取"""

    DATABASE_URL: str  # 必填，无默认值
    SECRET_KEY: str  # 必填，无默认值
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24小时
    CORS_ORIGINS: str = "http://localhost:5173"  # 逗号分隔的域名白名单
    ENVIRONMENT: str = "development"  # development / production

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()