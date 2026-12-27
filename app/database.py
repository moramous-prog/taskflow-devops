"""Connexion à la base de données et session SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings


class Base(DeclarativeBase):
    """Classe de base des modèles SQLAlchemy."""


def create_db_engine(database_url: str) -> Engine:
    """Crée un moteur SQLAlchemy adapté au type de base (SQLite ou PostgreSQL)."""
    if database_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
        if ":memory:" in database_url:
            # Une base SQLite en mémoire doit partager une seule connexion entre threads.
            return create_engine(
                database_url,
                connect_args=connect_args,
                poolclass=StaticPool,
            )
        return create_engine(database_url, connect_args=connect_args)
    return create_engine(database_url, pool_pre_ping=True)


engine = create_db_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Dépendance FastAPI : fournit une session de base de données par requête."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Crée les tables si elles n'existent pas encore."""
    from app import models  # noqa: F401  (enregistre les tables dans Base.metadata)

    Base.metadata.create_all(bind=engine)
