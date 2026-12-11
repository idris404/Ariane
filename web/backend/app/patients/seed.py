"""Seed patient identities from the synthetic CSV.

This first stage creates patients referenced by later stages through
`patient_id`. Only `patient_id`, `date_naissance`, and `sexe` come from the CSV;
names and locations are generated deterministically. Errors omit file values.
"""

import random
import uuid
from collections.abc import Collection, Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from app.constants.patients import (
    CSV_COLUMN_BIRTH,
    CSV_COLUMN_GENDER,
    SEED_CITIES,
    SEED_FEMALE_FIRSTNAMES,
    SEED_LASTNAMES,
    SEED_MALE_FIRSTNAMES,
    SEED_UUID_NAMESPACE,
    Gender,
)
from app.constants.seed import CSV_COLUMN_PATIENT_ID, SEED_BATCH_SIZE
from app.core.exceptions import SeedError
from app.core.seed import read_csv_rows
from app.patients.repository import PatientRepository

REQUIRED_CSV_COLUMNS = frozenset({CSV_COLUMN_PATIENT_ID, CSV_COLUMN_BIRTH, CSV_COLUMN_GENDER})


@dataclass(frozen=True)
class PatientSeedReport:
    read: int  # the lines retained (those of the requested set)
    inserted: int
    skipped: int = 0  # the CSV lines outside the requested set: neither read nor inserted


def patient_uuid_for(code: str) -> uuid.UUID:
    """The primary key (`id`) of the patient of a CSV line, deduced from their `patient_id`.

    Same `patient_id` → same `id`, at each execution and after a `--reset`: the URLs
    `/patients/{id}` remain valid."""
    return uuid.uuid5(SEED_UUID_NAMESPACE, code)


def build_patient_values(row: Mapping[str, str | None], line: int) -> dict[str, object]:
    """A CSV row → the values of a line `patients`. `line` is used only in errors."""
    # No `strip()` on the value: the seed of the synthetic patients reads the same `patient_id`
    # as it is, the two must meet again.
    code = row[CSV_COLUMN_PATIENT_ID] or ""
    if not code.strip():
        raise SeedError(f"ligne {line} : identifiant patient vide")

    try:
        gender = Gender(row[CSV_COLUMN_GENDER])
    except ValueError:
        raise SeedError(f"ligne {line} : genre inconnu") from None

    raw_birth = (row[CSV_COLUMN_BIRTH] or "").strip()
    try:
        birth = date.fromisoformat(raw_birth) if raw_birth else None
    except ValueError:
        raise SeedError(f"ligne {line} : date de naissance invalide") from None

    # Seed = the CSV identifier: same values at each execution, on any machine.
    rng = random.Random(code)
    firstnames = SEED_MALE_FIRSTNAMES if gender is Gender.MALE else SEED_FEMALE_FIRSTNAMES
    city, country = rng.choice(SEED_CITIES)

    return {
        "id": patient_uuid_for(code),
        "patient_id": code,
        "firstname": rng.choice(firstnames),
        "lastname": rng.choice(SEED_LASTNAMES),
        "birth": birth,
        "gender": gender,
        "city": city,
        "country": country,
    }


def _check_headers(headers: Sequence[str]) -> None:
    missing = REQUIRED_CSV_COLUMNS - set(headers)
    if missing:
        raise SeedError(f"colonnes absentes du CSV : {', '.join(sorted(missing))}")


def read_patient_values(csv_path: Path) -> Iterator[dict[str, object]]:
    for line, row in read_csv_rows(csv_path, _check_headers):
        yield build_patient_values(row, line)


async def seed_patients(
    repository: PatientRepository,
    csv_path: Path,
    only_patient_ids: Collection[str] | None = None,
) -> PatientSeedReport:
    """Insert CSV patients; `only_patient_ids` limits the set: the other lines are
    counted as excluded and are not inserted (`None`: entire CSV)."""
    read = inserted = skipped = 0
    batch: list[dict[str, object]] = []
    for line, row in read_csv_rows(csv_path, _check_headers):
        if only_patient_ids is not None and (row[CSV_COLUMN_PATIENT_ID] or "") not in only_patient_ids:
            skipped += 1
            continue
        batch.append(build_patient_values(row, line))
        if len(batch) == SEED_BATCH_SIZE:
            inserted += await repository.add_many_ignoring_existing(batch)
            read += len(batch)
            batch = []
    if batch:
        inserted += await repository.add_many_ignoring_existing(batch)
        read += len(batch)
    return PatientSeedReport(read=read, inserted=inserted, skipped=skipped)
