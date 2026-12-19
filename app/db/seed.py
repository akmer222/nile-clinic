from datetime import date, datetime, time, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Doctor, Slot

DOCTORS = [
    dict(name="Dr. Adel", specialty="Internal Medicine", fee=450,
         days="Sunday,Tuesday,Thursday", start_time=time(17, 0), end_time=time(21, 0)),
    dict(name="Dr. Mona", specialty="Dermatology", fee=350,
         days="Saturday,Monday", start_time=time(14, 0), end_time=time(18, 0)),
]
SLOT_MINUTES = 30
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def seed(session: Session) -> None:
    """Adds the doctors once, and makes sure every working day of the next few weeks has its slots.
    Safe to run at every startup: existing rows are left alone."""
    with session.begin():
        if session.scalar(select(func.count()).select_from(Doctor)) == 0:
            session.add_all([Doctor(**d) for d in DOCTORS])
            session.flush()

        rows = []
        today = date.today()
        for doctor in session.scalars(select(Doctor)):
            working_days = doctor.days.split(",")
            for offset in range(settings.seed_days + 1):
                day = today + timedelta(days=offset)
                if WEEKDAYS[day.weekday()] not in working_days:
                    continue
                current = datetime.combine(day, doctor.start_time)
                end = datetime.combine(day, doctor.end_time)
                while current < end:
                    rows.append({"doctor_id": doctor.id, "starts_at": current})
                    current += timedelta(minutes=SLOT_MINUTES)
        if rows:
            session.execute(
                pg_insert(Slot).values(rows).on_conflict_do_nothing(index_elements=["doctor_id", "starts_at"])
            )
