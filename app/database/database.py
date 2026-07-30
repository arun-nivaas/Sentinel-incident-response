from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.exception import DatabaseException
from app.core.settings import settings

DATABASE_URL = settings.database_url

if not DATABASE_URL:
    raise DatabaseException(
        message="DATABASE_URL is not set", details="Check your .env configuration"
    )

db_url = DATABASE_URL

if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
elif "+psycopg2" in db_url:
    db_url = db_url.replace("+psycopg2", "", 1)
elif "+asyncpg" in db_url:
    pass

# Now force asyncpg
if not db_url.startswith("postgresql+asyncpg://"):
    db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)

engine = create_async_engine(db_url, connect_args={"ssl": False})

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as db:
        yield db
