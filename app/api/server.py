from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.errors import register_error_handlers
from app.api.routers import appointments, chat, doctors, documents, health
from app.core.config import settings
from app.core.log import setup_logging
from app.providers.llm import LLMProvider
from app.services.booking import BookingService
from app.services.clinic import ClinicService
from app.services.doctors import DoctorService
from app.services.documents import DocumentService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Build every service once, at startup. A missing file fails here, not on the first request."""
    doctor_service = DoctorService()
    app.state.doctors = doctor_service
    app.state.booking = BookingService(doctor_service)
    app.state.clinic = ClinicService(LLMProvider(), settings.clinic_info_path.read_text(encoding="utf-8"))
    app.state.documents = DocumentService()
    yield


def create_app() -> FastAPI:
    setup_logging()
    app = FastAPI(title=f"{settings.clinic_name} API", version="0.2.0", lifespan=lifespan)
    register_error_handlers(app)
    for module in (health, chat, doctors, documents, appointments):
        app.include_router(module.router)
    return app


app = create_app()