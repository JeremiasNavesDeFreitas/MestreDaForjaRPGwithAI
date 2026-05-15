"""
Sessão e engine do banco de dados.
Usa SQLAlchemy sync com thread-pool para SQLite no MVP.
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from app.core.config import get_settings
from app.models.database import Base

settings = get_settings()

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={
        "check_same_thread": False,  # necessário para SQLite + FastAPI
    },
    pool_pre_ping=True,
    echo=settings.DEBUG,
)

# Habilita WAL mode e foreign keys no SQLite
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables():
    """Cria todas as tabelas (usado no startup)."""
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Dependency injection do FastAPI para a sessão do DB."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
