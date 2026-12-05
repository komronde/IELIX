from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import DeclarativeBase  # pyright: ignore[reportMissingImports]

from .config import get_settings

_settings = get_settings()

engine = create_async_engine(
    _settings.async_database_url,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session


async def init_db() -> None:
    from . import models  # noqa: F401  (register tables)

    from sqlalchemy import text  # pyright: ignore[reportMissingImports]

    async with engine.begin() as conn:
        # Serialise schema creation across multiple uvicorn workers.
        await conn.execute(text("select pg_advisory_xact_lock(727274)"))
        await conn.run_sync(Base.metadata.create_all)
