import datetime as dt

from pydantic import BaseModel, Field


class RescheduleRequest(BaseModel):
    date: dt.date
    time: dt.time


class MoveItem(BaseModel):
    appointment_id: int = Field(gt=0)
    date: dt.date
    time: dt.time


class RushMoveRequest(BaseModel):
    moves: list[MoveItem] = Field(min_length=1, max_length=50)
