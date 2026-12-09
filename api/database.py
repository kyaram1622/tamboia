"""Configuración de la conexión y sesiones de base de datos."""

import os
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

load_dotenv()


class Base(DeclarativeBase):
    """Base declarativa para los modelos SQLAlchemy."""


def normalizar_database_url(database_url: str) -> str:
    """Adapta URLs PostgreSQL al controlador Psycopg 3 instalado."""
    if database_url.startswith("postgres://"):
        database_url = "postgresql://" + database_url.removeprefix("postgres://")

    url = make_url(database_url)
    if url.get_backend_name() == "postgresql" and url.drivername == "postgresql":
        url = url.set(drivername="postgresql+psycopg")
    return url.render_as_string(hide_password=False)


def _crear_engine():
    database_url = os.getenv("DATABASE_URL", "sqlite:///./tamboia.db")
    database_url = normalizar_database_url(database_url)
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
