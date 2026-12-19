"""The schema. The database guards its own rules: NOT NULL, keys, UNIQUE and CHECK live here,
so bad data is refused even if it doesn't come through the API."""
from datetime import datetime, time

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Time, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Doctor(Base):
    __tablename__ = "doctors"
    __table_args__ = (CheckConstraint("fee > 0", name="ck_doctors_fee_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    specialty: Mapped[str] = mapped_column(String(100))
    fee: Mapped[int]
    days: Mapped[str] = mapped_column(String(100))  # "Sunday,Tuesday,Thursday"
    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)


class Patient(Base):
    __tablename__ = "patients"
    __table_args__ = (
        CheckConstraint("length(trim(full_name)) >= 2", name="ck_patients_name_length"),
        CheckConstraint("phone ~ '^01[0125][0-9]{8}$'", name="ck_patients_phone_format"),
        # NOT UNIQUE(phone) alone: one mother can book for three children with one phone.
        UniqueConstraint("phone", "full_name", name="uq_patients_phone_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str] = mapped_column(String(20))


class Slot(Base):
    __tablename__ = "slots"
    __table_args__ = (UniqueConstraint("doctor_id", "starts_at", name="uq_slots_doctor_start"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctors.id"))
    starts_at: Mapped[datetime] = mapped_column(DateTime)


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"))
    # UNIQUE: one booking per slot. This is the database's last line of defence against double booking.
    slot_id: Mapped[int] = mapped_column(ForeignKey("slots.id"), unique=True)
    # UNIQUE: a "ticket number" per request, so a retry can't book twice. NULL = the client sent no key.
    idempotency_key: Mapped[str | None] = mapped_column(String(100), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
