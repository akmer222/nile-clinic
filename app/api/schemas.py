import datetime as dt

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)


class ChatResponse(BaseModel):
    answer: str


class DoctorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    specialty: str
    days: list[str]
    start: dt.time
    end: dt.time
    fee: int


class AppointmentRequest(BaseModel):
    doctor_id: int = Field(gt=0)
    date: dt.date
    time: dt.time
    patient_name: str = Field(min_length=2, max_length=60)
    phone: str = Field(pattern=r"^01[0125]\d{8}$")


class AppointmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    doctor_id: int
    doctor_name: str
    date: dt.date
    time: dt.time
    patient_name: str
    phone: str

class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    document_id: str
    filename: str
    sections: int
    chunks: int