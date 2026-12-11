from enum import StrEnum
from pathlib import Path
from typing import Final

# seed.py → constants → app → backend → web → repository root (parents[4])
DEFAULT_PATIENTS_CSV_PATH: Final = (
    Path(__file__).resolve().parents[4] / "data-model" / "data" / "patients_synthetiques_v3.csv"
)
DEFAULT_SERUM_HISTORY_CSV_PATH: Final = (
    Path(__file__).resolve().parents[4] / "data-model" / "data" / "serum_test_history.csv"
)

# Line 1 of file = header: data starts at line 2.
FIRST_CSV_DATA_LINE: Final = 2

# asyncpg rejects more than 32,767 parameters per request. A batch = (rows × columns) parameters:
# the patients_synthetics table (~70 columns) therefore requires less than ~460 lines per batch.
ASYNCPG_MAX_QUERY_ARGUMENTS: Final = 32767
SEED_BATCH_SIZE: Final = 400

# CSV column that identifies a line; both contexts (patients, synthetic patients) read it.
CSV_COLUMN_PATIENT_ID: Final = "patient_id"


# Demo account created by seed step `users`. LOCAL DEVELOPMENT ONLY.
# The email and password come from web/.env (SEED_USER_EMAIL, SEED_USER_PASSWORD): see
# `SeedSettings` (core/config.py). Only the account rights are fixed, so here.
SEED_USER_IS_SUPERUSER: Final = True
SEED_USER_IS_VERIFIED: Final = True  # email verification does not exist yet
SEED_USER_ENV_ERROR: Final = (
    "SEED_USER_EMAIL et SEED_USER_PASSWORD doivent être définies, avec un email et un mot de passe "
    "valides, dans web/.env (voir .env.example)"
)


class SeedStage(StrEnum):
    """Seed steps, in order; synthetic cases, serum tests, and history depend on patients.

    `featured` creates its own patient (fictitious file, excluding CSV): it does not depend on any other
    step. `users` is independent of CSV: it does not read or depend on patients."""

    PATIENTS = "patients"
    SYNTHETIC_PATIENTS = "synthetic"
    SERUM_TESTS = "serum"
    PATIENT_HISTORY = "history"
    FEATURED_PATIENT = "featured"
    USERS = "users"
