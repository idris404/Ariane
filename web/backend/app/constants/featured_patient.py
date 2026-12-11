from dataclasses import dataclass
from datetime import date
from typing import Final

from app.constants.patient_history import HistoryKind
from app.constants.patients import Gender
from app.constants.serum_tests import SerumProfile


@dataclass(frozen=True)
class FeaturedSerumTest:
    """A serum sample: date and values of the five antigens (the `*_output` are calculated)."""

    test_date: date
    b12: int
    b13: int
    dr53: int
    dr51: int
    dq10: int


@dataclass(frozen=True)
class FeaturedEvent:
    """A historical event, dated as is (not linked to the transplant like `HISTORY_EVENTS`)."""

    code: str
    kind: HistoryKind
    title: str
    detail: str
    occurred_on: date


@dataclass(frozen=True)
class FeaturedPatient:
    """A record defined here, outside the CSV: the patient, their serum samples and their history."""

    patient_id: str
    firstname: str
    lastname: str
    birth: date
    gender: Gender
    city: str
    country: str
    graft_date: date
    profile: SerumProfile
    serum_tests: tuple[FeaturedSerumTest, ...]
    events: tuple[FeaturedEvent, ...]


# One serum sample per year; profile A (constant): each antigen keeps the same value for all samples.
FEATURED_TEST_DATES: Final = (
    date(2021, 4, 12),
    date(2022, 4, 11),
    date(2023, 4, 10),
    date(2024, 4, 8),
    date(2025, 4, 14),
    date(2026, 4, 13),
)
FEATURED_STABLE_VALUES: Final = {"b12": 120, "b13": 640, "dr53": 365, "dr51": 1180, "dq10": 290}

# Synthetic demonstration record, highlighted. Identity, dates and values
# are entirely synthetic and do not identify any public figure.
# `patient_id`: “DEMO-” ranks before “HIS-” and “SYN-”, so tthe patient record opens any list
# sorted by `patient_id` (the “To sign” queue). Age 28 on date of birth below
# (until June 19, 2027). Profile `A` (constant): it is one of the “To be signed” cases.
FEATURED_PATIENT: Final = FeaturedPatient(
    patient_id="DEMO-0001",
    firstname="Alex",
    lastname="Martin",
    birth=date(1998, 6, 20),
    gender=Gender.MALE,
    city="Paris",
    country="France",
    graft_date=date(2020, 9, 14),
    profile=SerumProfile.CONSTANT,
    serum_tests=tuple(
        FeaturedSerumTest(test_date, **FEATURED_STABLE_VALUES)
        for test_date in FEATURED_TEST_DATES
    ),
    events=(
        FeaturedEvent(
            code="followup",
            kind=HistoryKind.CONSULTATION,
            title="Consultation de suivi",
            detail="Contrôle immunologique de routine · exemple fictif",
            occurred_on=date(2026, 10, 5),
        ),
    ),
)
