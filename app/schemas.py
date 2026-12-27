"""Schémas Pydantic (validation des entrées et sérialisation des sorties)."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import TaskPriority, TaskStatus


class TaskBase(BaseModel):
    """Champs communs à la création et à la lecture d'une tâche."""

    title: str = Field(min_length=1, max_length=200, examples=["Préparer la démonstration"])
    description: str | None = Field(default=None, max_length=2000)
    priority: TaskPriority = TaskPriority.medium
    due_date: date | None = None

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Le titre ne peut pas être vide")
        return value

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None


class TaskCreate(TaskBase):
    """Données reçues à la création d'une tâche."""


class TaskUpdate(BaseModel):
    """Mise à jour partielle : seuls les champs fournis sont modifiés."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_date: date | None = None

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Le titre ne peut pas être vide")
        return value

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None


class TaskRead(TaskBase):
    """Tâche renvoyée par l'API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    status: TaskStatus
    created_at: datetime
    updated_at: datetime


class TaskList(BaseModel):
    """Liste paginée (ici filtrée) de tâches."""

    items: list[TaskRead]
    total: int


class TaskStats(BaseModel):
    """Statistiques globales sur les tâches."""

    total: int
    todo: int
    done: int
    completion_rate: float


class HealthResponse(BaseModel):
    """Réponse du contrôle de santé."""

    status: str
    database: str
    version: str
