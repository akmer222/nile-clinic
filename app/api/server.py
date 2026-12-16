from fastapi import FastAPI

from app.api.errors import register_error_handlers
from app.api.routers import appointments, chat, doctors, health
from app.core.config import settings
from app.core.log import setup_logging


def create_app() -> FastAPI:
    setup_logging()
    app = FastAPI(title=f"{settings.clinic_name} API", version="0.1.0")
    register_error_handlers(app)
    for module in (health, chat, doctors, appointments):
        app.include_router(module.router)
    return app


app = create_app()