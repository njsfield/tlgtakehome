from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import SQLModel, create_engine, Session
from sqlmodel.ext.asyncio.session import AsyncSession
from settings import settings


def _async_url(url: str) -> str:
    return url.replace("sqlite:///", "sqlite+aiosqlite:///", 1)


engine = create_async_engine(_async_url(settings.database_url), echo=False)
sync_engine = create_engine(settings.database_url, echo=False)


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session():
    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session


def get_sync_session():
    with Session(sync_engine) as session:
        yield session
