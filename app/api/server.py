from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.errors import register_error_handlers
from app.api.routers import appointments, chat, doctors, documents, health
from app.core.config import settings
from app.core.log import setup_logging
from app.db.seed import seed
from app.db.session import SessionLocal, engine, init_db
from app.providers.llm import LLMProvider
from app.services.clinic import ClinicService
from app.services.documents import DocumentService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: tables, doctors and slots in PostgreSQL, then the services that live as long as the app.
    If the database isn't running, the app fails HERE, with a clear error, not on the first request."""
    init_db()
    with SessionLocal() as session:
        seed(session)
    app.state.clinic = ClinicService(LLMProvider(), settings.clinic_info_path.read_text(encoding="utf-8"))
    app.state.documents = DocumentService()
    yield
    engine.dispose()  # close the database connections on shutdown


def create_app() -> FastAPI:
    setup_logging()
    app = FastAPI(title=f"{settings.clinic_name} API", version="0.3.0", lifespan=lifespan)
    register_error_handlers(app)
    for module in (health, chat, doctors, documents, appointments):
        app.include_router(module.router)
    return app


app = create_app()
