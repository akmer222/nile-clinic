from fastapi import APIRouter, Depends, Query

from app.api.deps import get_doctor_service
from app.api.schemas import DoctorOut
from app.services.doctors import DoctorService

router = APIRouter(tags=["doctors"])


@router.get("/doctors", response_model=list[DoctorOut])
def list_doctors(
    max_fee: int | None = Query(default=None, gt=0),
    service: DoctorService = Depends(get_doctor_service),
):
    return [DoctorOut.model_validate(d) for d in service.list_doctors(max_fee=max_fee)]


@router.get("/specialties", response_model=list[str])
def list_specialties(service: DoctorService = Depends(get_doctor_service)):
    return service.list_specialties()