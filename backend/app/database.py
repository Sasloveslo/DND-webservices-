from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import settings
import os

# Для SQLite (синхронный)
SYNC_DATABASE_URL = "sqlite:///./dnd_game.db"

# Для SQLite (асинхронный) — для async/await
ASYNC_DATABASE_URL = "sqlite+aiosqlite:///./dnd_game.db"

# Для PostgreSQL (продакшен) — раскомментировать при деплое
# SYNC_DATABASE_URL = f"postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
# ASYNC_DATABASE_URL = f"postgresql+asyncpg://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"

# Синхронный движок (для миграций)
sync_engine = create_engine(SYNC_DATABASE_URL, connect_args={"check_same_thread": False})

# Асинхронный движок (для работы в FastAPI)
async_engine = create_async_engine(ASYNC_DATABASE_URL, echo=True)

# Фабрика сессий
AsyncSessionLocal = sessionmaker(
    async_engine, class_=AsyncSession, expire_on_commit=False
)

# Базовый класс для моделей
Base = declarative_base()

# Функция для получения сессии
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

# Функция для создания таблиц
def init_db():
    from .models.db_models import Base
    Base.metadata.create_all(bind=sync_engine)
    print("✅ Database tables created!")
