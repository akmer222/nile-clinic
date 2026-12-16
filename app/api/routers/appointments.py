from fastapi import APIRouter, Depends

from app.api.deps import get_booking_service
from app.api.schemas import AppointmentOut, AppointmentRequest
from app.services.booking import BookingService

router = APIRouter(tags=["appointments"])


@router.post("/appointments", response_model=AppointmentOut, status_code=201)
def create_appointment(body: AppointmentRequest, service: BookingService = Depends(get_booking_service)):
    appointment = service.book(
        doctor_id=body.doctor_id,
        day=body.date,
        at=body.time,
        patient_name=body.patient_name,
        phone=body.phone,
    )
    return AppointmentOut.model_validate(appointment)