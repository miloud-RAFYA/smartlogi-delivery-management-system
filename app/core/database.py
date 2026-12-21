from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase , sessionmaker,Session
from app.core.config import settings
from collections.abc import Generator

DATABASE_URL =(
    settings.DATABASE_URL
    or(
        f"postgresql+psycopg://{settings.POSTGRES_USER}:"
        f"{settings.POSTGRES_PASSWORD}@db:5432/"
        f"{settings.POSTGRES_DB}"
    )
)
engine=create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=settings.APP_DEBUG
)
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)
class Base(DeclarativeBase):
    pass

def get_db()-> Generator[Session,None,None]:
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()