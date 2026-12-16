from functools import lru_cache

from app.core.config import settings
from app.providers.llm import LLMProvider
from app.services.booking import BookingService
from app.services.clinic import ClinicService
from app.services.doctors import DoctorService


@lru_cache
def get_doctor_service() -> DoctorService:
    return DoctorService()


@lru_cache
def get_booking_service() -> BookingService:
    return BookingService(get_doctor_service())


@lru_cache
def get_clinic_service() -> ClinicService:
    clinic_info = settings.clinic_info_path.read_text(encoding="utf-8")
    return ClinicService(LLMProvider(), clinic_info)