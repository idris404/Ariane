import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.patients.schemas import PatientRead


class SignQueueRead(BaseModel):
    """The “To be signed” queue: the first simple cases and the total number of remaining cases."""

    items: list[PatientRead]
    remaining: int


class SignatureCreate(BaseModel):
    """Input: the UUID of the patient to sign (not their `patient_id`)."""

    model_config = ConfigDict(extra="forbid")

    patient_id: uuid.UUID


class SignatureRead(BaseModel):
    """A signature. `patient_id` is the functional identifier (“HIS-00355”)."""

    model_config = ConfigDict(from_attributes=True)

    patient_id: str
    signed_by: uuid.UUID
    signed_at: datetime
