from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.auth.dependencies import current_active_user
from app.constants.consultations import (
    CONSULT_QUEUE_PATH,
    CONSULTATIONS_ROUTER_PREFIX,
    CONSULTATIONS_ROUTER_TAG,
)
from app.consultations.dependencies import get_consultation_service
from app.consultations.schemas import ConsultQueueQuery
from app.consultations.services import ConsultationService
from app.core.pagination import Page
from app.patients.schemas import PatientRead

# Health Data: All context routes require a valid session.
router = APIRouter(
    prefix=CONSULTATIONS_ROUTER_PREFIX,
    tags=[CONSULTATIONS_ROUTER_TAG],
    dependencies=[Depends(current_active_user)],
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Missing token or inactive user."}},
)


@router.get(CONSULT_QUEUE_PATH, response_model=Page[PatientRead])
async def consult_queue(
    query: Annotated[ConsultQueueQuery, Query()],
    service: ConsultationService = Depends(get_consultation_service),
) -> Page[PatientRead]:
    """Summary cases with fluctuating serum monitoring, paginated, to consult (not to sign)."""
    return await service.queue(query)
