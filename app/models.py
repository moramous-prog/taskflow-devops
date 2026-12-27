"""Modèles SQLAlchemy de l'application."""

import enum
from datetime import date, datetime

from sqlalchemy import Date, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class TaskStatus(enum.StrEnum):
    """Statut d'une tâche."""

    todo = "todo"
    done = "done"


class TaskPriority(enum.StrEnum):
    """Priorité d'une tâche."""

    low = "low"
    medium = "medium"
    high = "high"


class Task(Base):
    """Table des tâches."""

    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), default=TaskStatus.todo.value, nullable=False, index=True
    )
    priority: Mapped[str] = mapped_column(
        String(20), default=TaskPriority.medium.value, nullable=False, index=True
    )
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
