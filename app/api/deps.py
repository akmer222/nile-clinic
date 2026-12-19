from fastapi import Request

from app.services.booking import BookingService
from app.services.clinic import ClinicService
from app.services.doctors import DoctorService
from app.services.documents import DocumentService


def get_doctor_service(request: Request) -> DoctorService:
    return request.app.state.doctors


def get_booking_service(request: Request) -> BookingService:
    return request.app.state.booking


def get_clinic_service(request: Request) -> ClinicService:
    return request.app.state.clinic


def get_document_service(request: Request) -> DocumentService:
    return request.app.state.documents