from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Slot


class SlotRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, slot_id: int) -> Slot | None:
        return self._session.get(Slot, slot_id)

    def find(self, doctor_id: int, starts_at: datetime, lock: bool) -> Slot | None:
        """lock=True runs SELECT ... FOR UPDATE: the row is ours until we commit or roll back,
        and anyone else who asks for it waits. That is the rule "grab the slot, then look"."""
        stmt = select(Slot).where(Slot.doctor_id == doctor_id, Slot.starts_at == starts_at)
        if lock:
            stmt = stmt.with_for_update()
        return self._session.scalar(stmt)
