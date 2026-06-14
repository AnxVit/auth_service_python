from pydantic_settings import SettingsConfigDict, BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Auth service"
    ENV: str = "local"

    JWT_SECRET: str
    JWT_ALG: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15

    SQLITE_PATH: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()