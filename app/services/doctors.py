from dataclasses import dataclass
from datetime import time

from app.core.errors import NotFoundError


@dataclass(frozen=True)
class Doctor:
    id: int
    name: str
    specialty: str
    days: tuple[str, ...]
    start: time
    end: time
    fee: int


# Temporary in-memory data. Sessions 5-6 move this to a database.
DOCTORS = [
    Doctor(1, "Dr. Adel", "Internal Medicine", ("Sunday", "Tuesday", "Thursday"), time(17, 0), time(21, 0), 450),
    Doctor(2, "Dr. Mona", "Dermatology", ("Saturday", "Monday"), time(14, 0), time(18, 0), 350),
]


class DoctorService:
    def list_doctors(self, max_fee: int | None = None) -> list[Doctor]:
        return [d for d in DOCTORS if max_fee is None or d.fee <= max_fee]

    def get(self, doctor_id: int) -> Doctor:
        for doctor in DOCTORS:
            if doctor.id == doctor_id:
                return doctor
        raise NotFoundError(f"Doctor {doctor_id} not found")

    def list_specialties(self) -> list[str]:
        return sorted({d.specialty for d in DOCTORS})