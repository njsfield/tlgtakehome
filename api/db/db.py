from pydantic_settings import BaseSettings
from sqlmodel import SQLModel, Session, create_engine


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///database.db"


settings = Settings()
engine = create_engine(settings.DATABASE_URL, echo=False)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    return Session(engine)
