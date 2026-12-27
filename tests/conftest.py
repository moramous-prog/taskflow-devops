"""Fixtures partagées par les tests."""

import os

# Par défaut les tests utilisent SQLite en mémoire ; en CI, DATABASE_URL
# pointe vers le service PostgreSQL pour valider la vraie intégration.
os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("APP_ENV", "test")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def reset_database():
    """Repart d'une base de données vide avant chaque test."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    """Client HTTP de test branché sur l'application FastAPI."""
    with TestClient(app) as test_client:
        yield test_client
