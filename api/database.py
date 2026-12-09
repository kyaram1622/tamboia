"""Configuración de la conexión y sesiones de base de datos."""

import os
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

load_dotenv()


class Base(DeclarativeBase):
    """Base declarativa para los modelos SQLAlchemy."""


def _crear_engine():
    database_url = os.getenv("DATABASE_URL", "sqlite:///./tamboia.db")
    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    return create_engine(database_url, connect_args=connect_args, pool_pre_ping=True)


engine = _crear_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db() -> Generator[Session, None, None]:
    """Proporciona una sesión por solicitud y garantiza su cierre."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
