import uuid
from enum import StrEnum
from typing import Final

from app.constants.patients import PATIENTS_ROUTER_PREFIX

# Routes
SYNTHETIC_PATIENTS_ROUTER_PREFIX: Final = "/synthetic-patients"
SYNTHETIC_PATIENTS_ROUTER_TAG: Final = "synthetic-patients"
# Nested route: a patient's synthetic patients, /patients/{id}/synthetic-patients.
# `{id}` is the patient's UUID (their `id`), not his functional `patient_id` ("SYN-0001").
PATIENT_SYNTHETIC_PATIENTS_ROUTER_PREFIX: Final = (
    f"{PATIENTS_ROUTER_PREFIX}/{{id}}{SYNTHETIC_PATIENTS_ROUTER_PREFIX}"
)

# Table `patients_synthetiques`
SYNTHETIC_PATIENTS_TABLE_NAME: Final = "patients_synthetiques"
# Categorical columns (status, type, label): short text.
CATEGORY_MAX_LENGTH: Final = 100


class SyntheticPatientSortField(StrEnum):
    """Whitelist of columns the client can sort on."""

    PATIENT_ID = "patient_id"
    DATE_REFERENCE = "date_reference"
    DATE_NAISSANCE = "date_naissance"
    AGE = "age"
    JEU = "jeu"
    PHASE = "phase"
    STATUT_PARCOURS = "statut_parcours"
    STATUT_DATE = "statut_date"
    ORGANE = "organe"
    CREATED_AT = "created_at"


DEFAULT_SYNTHETIC_PATIENT_SORT_FIELD: Final = SyntheticPatientSortField.PATIENT_ID

# Seed ---------------------------------------------------------------------------------------
# The table includes all the columns of the CSV, with the same name in lowercase (`hla_A` → `hla_a`).
# Table columns that do not come from CSV:
SYNTHETIC_NON_CSV_COLUMNS: Final = frozenset({"id", "created_at"})

# The ID of a synthetic patient is derived from their `patient_id` (UUID v5): restart the seed
# finds the same IDs, so does not create duplicates.
SEED_SYNTHETIC_UUID_NAMESPACE: Final = uuid.UUID("b3d7e1f0-5a2c-4e68-9f14-7c8a0d2b6e35")
