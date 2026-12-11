import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from app.auth.dependencies import current_active_user
from app.constants.patients import PATIENTS_ROUTER_PREFIX, PATIENTS_ROUTER_TAG
from app.core.pagination import Page
from app.patients.dependencies import get_patient_service
from app.patients.schemas import PatientListQuery, PatientRead
from app.patients.services import PatientService

# Health Data: All context routes require a valid session.
router = APIRouter(
    prefix=PATIENTS_ROUTER_PREFIX,
    tags=[PATIENTS_ROUTER_TAG],
    dependencies=[Depends(current_active_user)],
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Missing token or inactive user."}},
)


@router.get("", response_model=Page[PatientRead])
async def list_patients(
    query: Annotated[PatientListQuery, Query()],
    service: PatientService = Depends(get_patient_service),
) -> Page[PatientRead]:
    """Paginated list, each patient with their serum tests and history.

    Search (`search`), filters, sorting (`sort_by`, `sort_order`): server side."""
    return await service.list_patients(query)


@router.get(
    "/{id}",
    response_model=PatientRead,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Patient not found."}},
)
async def get_patient(
    # `{id}`: the patient's UUID. Not `patient_id`, which is its functional identifier (“HIS-00355”).
    patient_uuid: Annotated[uuid.UUID, Path(alias="id")],
    service: PatientService = Depends(get_patient_service),
) -> PatientRead:
    return await service.get_patient(patient_uuid)
