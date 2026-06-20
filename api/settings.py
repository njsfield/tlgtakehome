from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///database.db"
    host: str = "0.0.0.0"
    port: int = 8000


settings = Settings()
