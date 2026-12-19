from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Doctor


class DoctorRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, doctor_id: int) -> Doctor | None:
        return self._session.get(Doctor, doctor_id)

    def list_all(self, max_fee: int | None = None) -> list[Doctor]:
        stmt = select(Doctor).order_by(Doctor.id)
        if max_fee is not None:
            stmt = stmt.where(Doctor.fee <= max_fee)
        return list(self._session.scalars(stmt))
