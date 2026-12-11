#!/usr/bin/env python3
"""Limit the patient count in ``serum_test_history.csv``.

The application adds one featured constant-profile patient to the generated
dataset. This script removes the last unprotected profile A patients to keep
999 in the CSV and 1,000 in the application. Patients with demo event histories
and fluctuating profile C patients are retained. The operation is deterministic
and does nothing when the target count is already met.

    PYTHONPATH=src python3 -m hla_data_model.limit_serum_patients [--patients 999]
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

DEFAULT_CSV_PATH = Path(__file__).resolve().parents[2] / "data" / "serum_test_history.csv"
DEFAULT_PATIENT_TARGET = 999

CONSTANT = "A"

# Demo patients with event histories remain in the file.
# See backend `constants/patient_history.py`.
PROTECTED_PATIENT_IDS = frozenset(
    {
        "HIS-00055", "SYN-0038", "HIS-00355", "HIS-00073", "HIS-00407",
        "SYN-0712", "HIS-00584", "HIS-00485", "HIS-00047", "HIS-00230",
    }
)

Row = dict[str, str]


def patient_ids(rows: Sequence[Row]) -> list[str]:
    """The `patient_id` in file order, without duplicates."""
    return list(dict.fromkeys(row["patient_id"] for row in rows))


def limit_patients(
    rows: Sequence[Row],
    target: int,
    protected: frozenset[str] = PROTECTED_PATIENT_IDS,
) -> tuple[list[Row], list[str]]:
    """Return rows for at most `target` patients and removed IDs, last first."""
    ordered = patient_ids(rows)
    surplus = len(ordered) - target
    if surplus <= 0:
        return [dict(row) for row in rows], []

    profile = {row["patient_id"]: row["profile"] for row in rows}
    candidates = [pid for pid in reversed(ordered) if profile[pid] == CONSTANT and pid not in protected]
    if len(candidates) < surplus:
        raise ValueError(f"{surplus} patients à retirer mais seulement {len(candidates)} retirables")

    removed = candidates[:surplus]
    gone = set(removed)
    return [dict(row) for row in rows if row["patient_id"] not in gone], removed


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV_PATH)
    parser.add_argument("--patients", type=int, default=DEFAULT_PATIENT_TARGET)
    args = parser.parse_args(argv)

    with args.csv.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)

    result, removed = limit_patients(rows, args.patients)
    if removed:
        with args.csv.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()
            writer.writerows(result)

    counts = Counter({row["patient_id"]: row["profile"] for row in result}.values())
    print(f"{len(removed)} patients retirés : {', '.join(removed) or '-'}")
    print(f"{len(patient_ids(result))} patients ; profils : {dict(sorted(counts.items()))}")


if __name__ == "__main__":
    main()
