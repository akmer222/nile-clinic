from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.db.models import Patient


class PatientRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, patient_id: int) -> Patient | None:
        return self._session.get(Patient, patient_id)

    def get_or_create(self, full_name: str, phone: str) -> Patient:
        # INSERT ... ON CONFLICT DO NOTHING: safe even if the same patient is created twice at once.
        self._session.execute(
            pg_insert(Patient)
            .values(full_name=full_name, phone=phone)
            .on_conflict_do_nothing(index_elements=["phone", "full_name"])
        )
        return self._session.scalar(select(Patient).where(Patient.phone == phone, Patient.full_name == full_name))
