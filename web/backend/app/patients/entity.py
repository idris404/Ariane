import uuid
from datetime import date, datetime
from typing import Annotated

from sqlalchemy import Date, DateTime, Enum, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.patients import (
    CITY_MAX_LENGTH,
    COUNTRY_MAX_LENGTH,
    FIRSTNAME_MAX_LENGTH,
    LASTNAME_MAX_LENGTH,
    PATIENT_CODE_MAX_LENGTH,
    PATIENTS_TABLE_NAME,
    Gender,
)
from app.core.database import Base

# Stores the value ("M" / "F") rather than the enum member name; VARCHAR, no native enum type
# (no migration tool to evolve a PostgreSQL type).
GenderColumn = Annotated[
    Gender,
    mapped_column(
        Enum(Gender, native_enum=False, values_callable=lambda members: [m.value for m in members])
    ),
]


class Patient(Base):
    """Table `patients`: identity only (no clinical data).

    `patient_id` is the patient's unique functional identifier ("HIS-00355", column
    `patient_id` from CSV); `id` is its technical primary key. Synthetic patients,
    serum tests and event history link through `patient_id`,
    not by their `id`."""

    __tablename__ = PATIENTS_TABLE_NAME

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    patient_id: Mapped[str] = mapped_column(String(PATIENT_CODE_MAX_LENGTH), unique=True)
    firstname: Mapped[str] = mapped_column(String(FIRSTNAME_MAX_LENGTH))
    lastname: Mapped[str] = mapped_column(String(LASTNAME_MAX_LENGTH))
    # Nullable: the source contains patients without a recorded birth date.
    birth: Mapped[date | None] = mapped_column(Date)
    gender: Mapped[GenderColumn]
    city: Mapped[str] = mapped_column(String(CITY_MAX_LENGTH))
    country: Mapped[str] = mapped_column(String(COUNTRY_MAX_LENGTH))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # `lazy="raise"`: explicit loading (`selectinload`), sorted by collection date.
    serum_tests: Mapped[list["SerumTest"]] = relationship(
        "SerumTest",
        back_populates="patient",
        lazy="raise",
        order_by="SerumTest.test_date",
    )
    # `lazy="raise"`: explicit loading (`selectinload`), sorted by event date.
    history: Mapped[list["PatientHistory"]] = relationship(
        "PatientHistory",
        back_populates="patient",
        lazy="raise",
        order_by="PatientHistory.occurred_on",
    )
