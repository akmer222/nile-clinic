from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Appointment


class AppointmentRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, appointment_id: int, lock: bool = False) -> Appointment | None:
        stmt = select(Appointment).where(Appointment.id == appointment_id)
        if lock:
            stmt = stmt.with_for_update()
        return self._session.scalar(stmt)

    def get_by_slot(self, slot_id: int) -> Appointment | None:
        return self._session.scalar(select(Appointment).where(Appointment.slot_id == slot_id))

    def get_by_key(self, key: str) -> Appointment | None:
        return self._session.scalar(select(Appointment).where(Appointment.idempotency_key == key))

    def add(self, patient_id: int, slot_id: int, idempotency_key: str | None) -> Appointment:
        appointment = Appointment(patient_id=patient_id, slot_id=slot_id, idempotency_key=idempotency_key)
        self._session.add(appointment)
        self._session.flush()  # sends the INSERT now, so a UNIQUE violation shows up here
        return appointment

    def move(self, appointment: Appointment, new_slot_id: int) -> None:
        appointment.slot_id = new_slot_id
        self._session.flush()
