import uuid
from dataclasses import dataclass
from enum import StrEnum
from typing import Final

# Table `serum_tests`: a row of `data-model/data/serum_test_history.csv`.
SERUM_TESTS_TABLE_NAME: Final = "serum_tests"
PROFILE_MAX_LENGTH: Final = 16

# The ID of a test is deduced from the pair (`patient_id`, `test_date`): restart the seed
# finds the same line and does not create a duplicate.
SEED_SERUM_UUID_NAMESPACE: Final = uuid.UUID("c3a91e47-6b20-4f58-9d14-8e2a7c0b5f61")

# CSV columns that are not table columns (raw header, before lowercase).
SERUM_NON_CSV_COLUMNS: Final = frozenset({"id", "created_at"})

# `*_output` is 1 when the value of the antigen reaches this threshold.
SERUM_POSITIVE_THRESHOLD: Final = 500


class SerumProfile(StrEnum):
    """Tracking stability. VARCHAR in the database, not a PostgreSQL enum.

    A: all stable specifications. B: part fluctuates. C: monitoring is very fluctuating."""

    CONSTANT = "A"
    INTERMEDIATE = "B"
    FLUCTUATING = "C"


SERUM_PROFILE_LABELS: Final[dict[SerumProfile, str]] = {
    SerumProfile.CONSTANT: "constant",
    SerumProfile.INTERMEDIATE: "intermédiaire",
    SerumProfile.FLUCTUATING: "fluctuant",
}


@dataclass(frozen=True)
class SerumAntigen:
    """A CSV antigen: its code (column), its displayed label, its result column."""

    code: str
    label: str
    output_code: str


SERUM_ANTIGENS: Final[tuple[SerumAntigen, ...]] = (
    SerumAntigen("b12", "B12", "b12_output"),
    SerumAntigen("b13", "B13", "b13_output"),
    SerumAntigen("dr53", "DR53", "dr53_output"),
    SerumAntigen("dr51", "DR51", "dr51_output"),
    SerumAntigen("dq10", "DQ10", "dq10_output"),
)
