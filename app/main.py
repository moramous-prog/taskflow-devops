"""Point d'entrée de l'application FastAPI TaskFlow."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import __version__
from app.database import get_db, init_db
from app.routers import tasks
from app.schemas import HealthResponse

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Initialise la base de données au démarrage de l'application."""
    init_db()
    yield


app = FastAPI(
    title="TaskFlow API",
    description="API REST de gestion de tâches — projet Ingénierie DevOps",
    version=__version__,
    lifespan=lifespan,
)
app.include_router(tasks.router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/health", response_model=HealthResponse, tags=["system"], summary="Contrôle de santé")
def health(db: Session = Depends(get_db)) -> HealthResponse:
    """Vérifie que l'application et la base de données répondent."""
    db.execute(text("SELECT 1"))
    return HealthResponse(status="ok", database="ok", version=__version__)


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """Sert l'interface web TaskFlow."""
    return FileResponse(STATIC_DIR / "index.html")
