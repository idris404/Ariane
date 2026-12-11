"""Seed synthetic records from the CSV into `patients_synthetiques`.

Only rows linked to existing patients through `patient_id` are inserted;
unmatched rows are counted. CSV values are converted to column types. Unknown
CSV columns are ignored, while missing expected columns fail the seed. Errors
omit file values.
"""

import uuid
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from itertools import batched
from pathlib import Path

from sqlalchemy import Column

from app.constants.seed import SEED_BATCH_SIZE
from app.constants.synthetic_patients import (
    SEED_SYNTHETIC_UUID_NAMESPACE,
    SYNTHETIC_NON_CSV_COLUMNS,
)
from app.core.exceptions import SeedError
from app.core.seed import read_csv_rows
from app.patients.services import PatientService
from app.synthetic_patients.entity import SyntheticPatient
from app.synthetic_patients.repository import SyntheticPatientRepository

BOOLEAN_LITERALS = {"true": True, "false": False}

# The entity defines CSV-backed columns; adding one includes it in the seed.
SYNTHETIC_CSV_COLUMNS: dict[str, Column] = {
    column.name: column
    for column in SyntheticPatient.__table__.columns
    if column.name not in SYNTHETIC_NON_CSV_COLUMNS
}


@dataclass(frozen=True)
class SyntheticSeedReport:
    read: int
    inserted: int
    without_patient: int  # lines whose patient does not exist: not inserted


def column_name_for(csv_header: str) -> str:
    """Column name based on a CSV header (`hla_A` → `hla_a`)."""
    return csv_header.lower()


def convert(column: Column, raw: str, line: int) -> object:
    """CSV text → Python value of the column type. Empty = NULL if the column allows it."""
    if raw == "":
        if column.nullable:
            return None
        raise SeedError(f"ligne {line} : colonne {column.name} vide")
    python_type = column.type.python_type
    try:
        if python_type is bool:
            return BOOLEAN_LITERALS[raw]
        if python_type is date:
            return date.fromisoformat(raw)
        return python_type(raw)  # str, int, float, Gender
    except (ValueError, KeyError):
        # Never the value of the file in the message: only where and which column.
        raise SeedError(f"ligne {line} : colonne {column.name} invalide") from None


def build_synthetic_values(row: Mapping[str, str | None], line: int) -> dict[str, object]:
    """A CSV row → the values of a line `patients_synthetiques`."""
    values: dict[str, object] = {}
    for header, raw in row.items():
        column = SYNTHETIC_CSV_COLUMNS.get(column_name_for(header)) if header else None
        if column is not None:  # otherwise: CSV column unknown to the table, ignored
            values[column.name] = convert(column, raw or "", line)
    values["id"] = uuid.uuid5(SEED_SYNTHETIC_UUID_NAMESPACE, str(values["patient_id"]))
    return values


def _check_headers(headers: Sequence[str]) -> None:
    present = {column_name_for(header) for header in headers}
    missing = set(SYNTHETIC_CSV_COLUMNS) - present
    if missing:
        raise SeedError(f"colonnes absentes du CSV : {', '.join(sorted(missing))}")


def read_synthetic_values(csv_path: Path) -> Iterator[dict[str, object]]:
    for line, row in read_csv_rows(csv_path, _check_headers):
        yield build_synthetic_values(row, line)


async def seed_synthetic_patients(
    repository: SyntheticPatientRepository, patients: PatientService, csv_path: Path
) -> SyntheticSeedReport:
    read = inserted = without_patient = 0
    for batch in batched(read_synthetic_values(csv_path), SEED_BATCH_SIZE):
        existing = await patients.existing_patient_ids({values["patient_id"] for values in batch})
        attachable = [values for values in batch if values["patient_id"] in existing]
        if attachable:
            inserted += await repository.add_many_ignoring_existing(attachable)
        without_patient += len(batch) - len(attachable)
        read += len(batch)
    return SyntheticSeedReport(read=read, inserted=inserted, without_patient=without_patient)
