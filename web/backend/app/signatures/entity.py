import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.constants.patients import PATIENT_CODE_MAX_LENGTH
from app.constants.signatures import PATIENT_SIGNATURES_TABLE_NAME
from app.core.database import Base
from app.users.entity import User


class PatientSignature(Base):
    """Table `patient_signatures`: validation of a simple case by a caregiver.

    One signature per patient (unique `patient_id`); it does not cancel itself. `signed_by` and
    `signed_at` ensure traceability.

    `patient_id` ("HIS-00355") is not a foreign key: `seed --reset` deletes and recreates
    `patients`, and a caregiver entry must survive this reset. The `patient_id` is stable
    from one seed to another, the signature therefore finds its patient."""

    __tablename__ = PATIENT_SIGNATURES_TABLE_NAME

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    patient_id: Mapped[str] = mapped_column(String(PATIENT_CODE_MAX_LENGTH), unique=True)
    signed_by: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey(f"{User.__tablename__}.id", ondelete="RESTRICT")
    )
    signed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
