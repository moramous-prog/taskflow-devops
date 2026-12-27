"""Configuration de l'application, chargée depuis les variables d'environnement."""

import os
from dataclasses import dataclass, field


def _database_url() -> str:
    return os.getenv("DATABASE_URL", "sqlite+pysqlite:///./taskflow.db")


def _app_env() -> str:
    return os.getenv("APP_ENV", "development")


@dataclass(frozen=True)
class Settings:
    """Paramètres applicatifs (surchargés par l'environnement)."""

    app_name: str = "TaskFlow"
    version: str = "1.0.0"
    database_url: str = field(default_factory=_database_url)
    app_env: str = field(default_factory=_app_env)


settings = Settings()
