import uuid
from enum import StrEnum
from typing import Final

# Routes
PATIENTS_ROUTER_PREFIX: Final = "/patients"
PATIENTS_ROUTER_TAG: Final = "patients"
PATIENT_NOT_FOUND_CODE: Final = "PATIENT_NOT_FOUND"

# Tables
PATIENTS_TABLE_NAME: Final = "patients"
# `patient_id`: unique functional identifier of a patient (“SYN-0001”), taken from the CSV.
PATIENT_CODE_MAX_LENGTH: Final = 50
FIRSTNAME_MAX_LENGTH: Final = 100
LASTNAME_MAX_LENGTH: Final = 100
CITY_MAX_LENGTH: Final = 100
COUNTRY_MAX_LENGTH: Final = 100


class Gender(StrEnum):
    """Same values as column `sexe` of the source CSV."""

    MALE = "M"
    FEMALE = "F"


class PatientSortField(StrEnum):
    """Whitelist of columns the client can sort on."""

    PATIENT_ID = "patient_id"
    FIRSTNAME = "firstname"
    LASTNAME = "lastname"
    BIRTH = "birth"
    GENDER = "gender"
    CITY = "city"
    COUNTRY = "country"
    CREATED_AT = "created_at"


DEFAULT_PATIENT_SORT_FIELD: Final = PatientSortField.LASTNAME

# Seed ---------------------------------------------------------------------------------------
# CSV columns that populate the `patients` (identity) table. Column `patient_id` is
# in constants/seed.py: both contexts read it.
CSV_COLUMN_BIRTH: Final = "date_naissance"
CSV_COLUMN_GENDER: Final = "sexe"

# A patient ID is derived from the `patient_id` of the CSV (UUID v5): rerunning the seed finds the
# same id, so doesn't create duplicates. It is also what connects a synthetic patient to the patient record.
SEED_UUID_NAMESPACE: Final = uuid.UUID("6f1c2a52-9d3e-4b7a-8c41-2f0e5b9a7d13")

# The CSV does not contain any last name, first name, city or country. They are taken from these lists, so
# deterministic from `patient_id`: these are fictitious identities, unrelated to a
# real person.
SEED_MALE_FIRSTNAMES: Final = (
    "Lucas", "Hugo", "Louis", "Jules", "Nathan", "Théo", "Adam", "Gabriel", "Léo", "Arthur",
    "Paul", "Antoine", "Maxime", "Thomas", "Julien", "Nicolas", "Pierre", "Mehdi", "Karim",
    "Samuel", "Yanis", "Romain", "Alexandre", "Mathieu", "Olivier",
)  # fmt: skip
SEED_FEMALE_FIRSTNAMES: Final = (
    "Emma", "Léa", "Chloé", "Camille", "Inès", "Sarah", "Manon", "Jade", "Louise", "Alice",
    "Clara", "Julie", "Marie", "Océane", "Laura", "Nina", "Zoé", "Amina", "Sofia", "Élodie",
    "Claire", "Anaïs", "Margaux", "Lucie", "Nadia",
)  # fmt: skip
SEED_LASTNAMES: Final = (
    "Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand", "Leroy",
    "Moreau", "Simon", "Laurent", "Lefebvre", "Michel", "Garcia", "David", "Bertrand", "Roux",
    "Vincent", "Fournier", "Morel", "Girard", "André", "Mercier", "Dupont", "Lambert", "Bonnet",
    "François", "Martinez", "Legrand", "Garnier", "Faure", "Rousseau", "Blanc", "Guérin",
    "Muller", "Henry", "Roussel", "Perrin", "Morin", "Mathieu", "Clément", "Gauthier", "Dumont",
    "Lopez", "Fontaine", "Chevalier", "Robin", "Masson",
)  # fmt: skip
# (ville, pays)
SEED_CITIES: Final = (
    ("Paris", "France"), ("Lyon", "France"), ("Marseille", "France"), ("Toulouse", "France"),
    ("Nice", "France"), ("Nantes", "France"), ("Strasbourg", "France"),
    ("Montpellier", "France"), ("Bordeaux", "France"), ("Lille", "France"),
    ("Rennes", "France"), ("Reims", "France"), ("Grenoble", "France"), ("Dijon", "France"),
    ("Angers", "France"), ("Bruxelles", "Belgique"), ("Liège", "Belgique"),
    ("Genève", "Suisse"), ("Lausanne", "Suisse"), ("Luxembourg", "Luxembourg"),
    ("Montréal", "Canada"),
)  # fmt: skip
