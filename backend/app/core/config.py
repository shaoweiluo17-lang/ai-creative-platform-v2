from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    APP_NAME: str = 'ai-creative-platform'
    APP_ENV: str = 'dev'
    APP_PORT: int = 18081

    MYSQL_HOST: str = '127.0.0.1'
    MYSQL_PORT: int = 3306
    MYSQL_DB: str = 'ai_creative_platform'
    MYSQL_USER: str = 'root'
    MYSQL_PASSWORD: str = 'root'

    REDIS_HOST: str = '127.0.0.1'
    REDIS_PORT: int = 6379
    REDIS_DB: int = 1
    REDIS_PASSWORD: str = ''

    JWT_SECRET: str = 'change-me'
    JWT_ALGORITHM: str = 'HS256'
    JWT_EXPIRE_HOURS: int = 24

    DEFAULT_USERNAME: str = 'admin'
    DEFAULT_PASSWORD: str = 'admin123'

    QWENPAW_WORKSPACE_ROOT: str = '/mnt/nas/qwenpaw/workspaces'
    QWENPAW_API_URL: str = 'http://127.0.0.1:18000'

    MONITOR_CACHE_TTL: int = 60


settings = Settings()
