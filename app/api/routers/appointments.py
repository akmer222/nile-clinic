from fastapi import APIRouter, Depends, Header

from app.api.booking_schemas import RescheduleRequest, RushMoveRequest
from app.api.deps import get_booking_service
from app.api.schemas import AppointmentOut, AppointmentRequest
from app.services.booking import BookingService, Move

router = APIRouter(tags=["appointments"])


@router.post("/appointments", response_model=AppointmentOut, status_code=201)
def create_appointment(
    body: AppointmentRequest,
    idempotency_key: str | None = Header(default=None, max_length=100),  # the "Idempotency-Key" header
    service: BookingService = Depends(get_booking_service),
):
    view = service.book(
        doctor_id=body.doctor_id,
        day=body.date,
        at=body.time,
        patient_name=body.patient_name,
        phone=body.phone,
        idempotency_key=idempotency_key,
    )
    return AppointmentOut.model_validate(view)


# Declared before /appointments/{appointment_id} so "rush-move" is never read as an id.
@router.post("/appointments/rush-move", response_model=list[AppointmentOut])
def rush_move(body: RushMoveRequest, service: BookingService = Depends(get_booking_service)):
    moves = [Move(m.appointment_id, m.date, m.time) for m in body.moves]
    return [AppointmentOut.model_validate(v) for v in service.rush_move(moves)]


@router.get("/appointments/{appointment_id}", response_model=AppointmentOut)
def get_appointment(appointment_id: int, service: BookingService = Depends(get_booking_service)):
    return AppointmentOut.model_validate(service.get(appointment_id))


@router.put("/appointments/{appointment_id}", response_model=AppointmentOut)
def reschedule_appointment(
    appointment_id: int,
    body: RescheduleRequest,
    service: BookingService = Depends(get_booking_service),
):
    return AppointmentOut.model_validate(service.reschedule(appointment_id, body.date, body.time))
