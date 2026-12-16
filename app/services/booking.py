import datetime as dt
from dataclasses import dataclass

from app.core.errors import ConflictError
from app.services.doctors import DoctorService

WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


@dataclass(frozen=True)
class Appointment:
    id: int
    doctor_id: int
    doctor_name: str
    date: dt.date
    time: dt.time
    patient_name: str
    phone: str


class BookingService:
    def __init__(self, doctors: DoctorService) -> None:
        self._doctors = doctors
        self._appointments: list[Appointment] = []

    def book(self, doctor_id: int, day: dt.date, at: dt.time, patient_name: str, phone: str) -> Appointment:
        doctor = self._doctors.get(doctor_id)  # raises NotFoundError (404)

        works_that_day = WEEKDAYS[day.weekday()] in doctor.days
        works_at_that_time = doctor.start <= at < doctor.end
        if not (works_that_day and works_at_that_time):
            raise ConflictError(f"{doctor.name} is not available at that time")

        if any(a.doctor_id == doctor_id and a.date == day and a.time == at for a in self._appointments):
            raise ConflictError("That slot is already booked")

        appointment = Appointment(len(self._appointments) + 1, doctor.id, doctor.name, day, at, patient_name, phone)
        self._appointments.append(appointment)
        return appointment