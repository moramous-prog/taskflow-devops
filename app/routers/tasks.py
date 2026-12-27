"""Endpoints REST de gestion des tâches."""

import enum

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task, TaskPriority, TaskStatus
from app.schemas import TaskCreate, TaskList, TaskRead, TaskStats, TaskUpdate

router = APIRouter(prefix="/api", tags=["tasks"])

NON_NULLABLE_UPDATE_FIELDS = ("title", "status", "priority")


def _get_task_or_404(task_id: int, db: Session) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tâche introuvable",
        )
    return task


def _count_by_status(db: Session) -> tuple[int, int]:
    rows = db.execute(select(Task.status, func.count(Task.id)).group_by(Task.status)).all()
    counts = dict(rows)
    todo = int(counts.get(TaskStatus.todo.value, 0))
    done = int(counts.get(TaskStatus.done.value, 0))
    return todo, done


@router.get("/tasks", response_model=TaskList, summary="Lister les tâches")
def list_tasks(
    db: Session = Depends(get_db),
    task_status: TaskStatus | None = Query(default=None, alias="status"),
    priority: TaskPriority | None = Query(default=None),
    search: str | None = Query(default=None, max_length=100),
) -> TaskList:
    """Retourne les tâches, avec filtres optionnels par statut, priorité et recherche."""
    stmt = select(Task)
    if task_status is not None:
        stmt = stmt.where(Task.status == task_status.value)
    if priority is not None:
        stmt = stmt.where(Task.priority == priority.value)
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(or_(Task.title.ilike(pattern), Task.description.ilike(pattern)))
    stmt = stmt.order_by(Task.created_at.desc(), Task.id.desc())
    tasks = list(db.scalars(stmt).all())
    return TaskList(items=tasks, total=len(tasks))


@router.post(
    "/tasks",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une tâche",
)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)) -> Task:
    task = Task(
        title=payload.title,
        description=payload.description,
        priority=payload.priority.value,
        due_date=payload.due_date,
        status=TaskStatus.todo.value,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/tasks/{task_id}", response_model=TaskRead, summary="Obtenir une tâche")
def get_task(task_id: int, db: Session = Depends(get_db)) -> Task:
    return _get_task_or_404(task_id, db)


@router.patch("/tasks/{task_id}", response_model=TaskRead, summary="Modifier une tâche")
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)) -> Task:
    task = _get_task_or_404(task_id, db)
    data = payload.model_dump(exclude_unset=True)

    for field_name in NON_NULLABLE_UPDATE_FIELDS:
        if field_name in data and data[field_name] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"Le champ '{field_name}' ne peut pas être null",
            )

    for field_name, value in data.items():
        if isinstance(value, enum.Enum):
            value = value.value
        setattr(task, field_name, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer une tâche",
)
def delete_task(task_id: int, db: Session = Depends(get_db)) -> Response:
    task = _get_task_or_404(task_id, db)
    db.delete(task)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/stats", response_model=TaskStats, summary="Statistiques des tâches")
def get_stats(db: Session = Depends(get_db)) -> TaskStats:
    todo, done = _count_by_status(db)
    total = todo + done
    completion_rate = round(done / total * 100, 1) if total else 0.0
    return TaskStats(total=total, todo=todo, done=done, completion_rate=completion_rate)
