"""Safe booking. Four promises:
  1. Saved means saved           -> data lives in PostgreSQL, one session per request
  2. One slot, one patient       -> lock the slot row (SELECT ... FOR UPDATE), THEN look, then write
  3. A retry never books twice   -> Idempotency-Key: a ticket number per request, UNIQUE in the table
  4. A move is all or nothing    -> one transaction per move (or per batch of moves)
"""
import datetime as dt
from dataclasses import dataclass

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError
from app.db.models import Appointment
from app.repositories.appointments import AppointmentRepository
from app.repositories.doctors import DoctorRepository
from app.repositories.patients import PatientRepository
from app.repositories.slots import SlotRepository


@dataclass(frozen=True)
class AppointmentView:
    id: int
    doctor_id: int
    doctor_name: str
    date: dt.date
    time: dt.time
    patient_name: str
    phone: str


@dataclass(frozen=True)
class Move:
    appointment_id: int
    date: dt.date
    time: dt.time


class BookingService:
    def __init__(self, session: Session, use_lock: bool = True) -> None:
        self._session = session
        self._lock = use_lock  # False only for the "what if there is no lock?" experiment
        self._doctors = DoctorRepository(session)
        self._slots = SlotRepository(session)
        self._patients = PatientRepository(session)
        self._appointments = AppointmentRepository(session)

    # ---------------------------------------------------------------- read
    def get(self, appointment_id: int) -> AppointmentView:
        with self._session.begin():
            appointment = self._appointments.get(appointment_id)
            if appointment is None:
                raise NotFoundError(f"Appointment {appointment_id} not found")
            return self._view(appointment)

    # ---------------------------------------------------------------- book
    def book(
        self,
        doctor_id: int,
        day: dt.date,
        at: dt.time,
        patient_name: str,
        phone: str,
        idempotency_key: str | None = None,
    ) -> AppointmentView:
        starts_at = dt.datetime.combine(day, at)
        try:
            with self._session.begin():  # ONE transaction: commit if we get out, roll back if we raise
                doctor = self._doctors.get(doctor_id)
                if doctor is None:
                    raise NotFoundError(f"Doctor {doctor_id} not found")

                # 1. grab the slot (lock the row) ... everyone else asking for it now waits here
                slot = self._slots.find(doctor_id, starts_at, lock=self._lock)
                if slot is None:
                    raise ConflictError(f"{doctor.name} is not available at that time")

                # 2. ... and only then look. (After the lock, what we see is the truth.)
                if idempotency_key:
                    previous = self._appointments.get_by_key(idempotency_key)
                    if previous is not None:  # a retry of a request we already served: same answer, no second booking
                        view = self._view(previous)
                        if previous.slot_id != slot.id or view.phone != phone:
                            raise ConflictError("This Idempotency-Key was already used for a different request")
                        return view
                if self._appointments.get_by_slot(slot.id) is not None:
                    raise ConflictError("That slot is already booked")

                # 3. write
                patient = self._patients.get_or_create(patient_name, phone)
                appointment = self._appointments.add(patient.id, slot.id, idempotency_key)
                return self._view(appointment)
        except IntegrityError as e:
            # The database refused (a UNIQUE rule caught a race that we did not prevent). Same answer: 409, not 500.
            raise ConflictError("That slot is already booked") from e

    # ---------------------------------------------------------------- move
    def reschedule(self, appointment_id: int, day: dt.date, at: dt.time) -> AppointmentView:
        try:
            with self._session.begin():
                return self._move(appointment_id, day, at)
        except IntegrityError as e:
            raise ConflictError("That slot is already booked") from e

    def rush_move(self, moves: list[Move]) -> list[AppointmentView]:
        """Several moves, ALL or NOTHING. One transaction: if any move fails, none of them happened.
        The moves run in the order given, so a move can use a slot that an earlier move just freed."""
        try:
            with self._session.begin():
                return [self._move(m.appointment_id, m.date, m.time) for m in moves]
        except IntegrityError as e:
            raise ConflictError("That slot is already booked") from e

    def _move(self, appointment_id: int, day: dt.date, at: dt.time) -> AppointmentView:
        """Must run inside a transaction. Safe to repeat: moving to the slot it is already in changes nothing."""
        appointment = self._appointments.get(appointment_id, lock=self._lock)
        if appointment is None:
            raise NotFoundError(f"Appointment {appointment_id} not found")
        current = self._slots.get(appointment.slot_id)
        target = self._slots.find(current.doctor_id, dt.datetime.combine(day, at), lock=self._lock)
        if target is None:
            raise ConflictError("The doctor is not available at that time")
        if target.id != appointment.slot_id:  # already there? then there is nothing to do
            if self._appointments.get_by_slot(target.id) is not None:
                raise ConflictError("That slot is already booked")
            self._appointments.move(appointment, target.id)
        return self._view(appointment)

    # ---------------------------------------------------------------- helpers
    def _view(self, appointment: Appointment) -> AppointmentView:
        slot = self._slots.get(appointment.slot_id)
        patient = self._patients.get(appointment.patient_id)
        doctor = self._doctors.get(slot.doctor_id)
        return AppointmentView(
            appointment.id, doctor.id, doctor.name, slot.starts_at.date(), slot.starts_at.time(),
            patient.full_name, patient.phone,
        )
