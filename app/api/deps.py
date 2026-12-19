from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_session
from app.services.booking import BookingService
from app.services.clinic import ClinicService
from app.services.doctors import DoctorService
from app.services.documents import DocumentService


# Built per request: they need this request's database session.
def get_doctor_service(session: Session = Depends(get_session)) -> DoctorService:
    return DoctorService(session)


def get_booking_service(session: Session = Depends(get_session)) -> BookingService:
    return BookingService(session, use_lock=settings.use_row_lock)


# Built once at startup (see lifespan in server.py).
def get_clinic_service(request: Request) -> ClinicService:
    return request.app.state.clinic


def get_document_service(request: Request) -> DocumentService:
    return request.app.state.documents
