from dataclasses import dataclass
from datetime import time

from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.models import Doctor as DoctorRow
from app.repositories.doctors import DoctorRepository


@dataclass(frozen=True)
class Doctor:
    id: int
    name: str
    specialty: str
    days: tuple[str, ...]
    start: time
    end: time
    fee: int


def _to_doctor(row: DoctorRow) -> Doctor:
    return Doctor(row.id, row.name, row.specialty, tuple(row.days.split(",")), row.start_time, row.end_time, row.fee)


class DoctorService:
    def __init__(self, session: Session) -> None:
        self._doctors = DoctorRepository(session)

    def list_doctors(self, max_fee: int | None = None) -> list[Doctor]:
        return [_to_doctor(row) for row in self._doctors.list_all(max_fee)]

    def get(self, doctor_id: int) -> Doctor:
        row = self._doctors.get(doctor_id)
        if row is None:
            raise NotFoundError(f"Doctor {doctor_id} not found")
        return _to_doctor(row)

    def list_specialties(self) -> list[str]:
        return sorted({row.specialty for row in self._doctors.list_all()})
