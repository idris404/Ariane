#!/usr/bin/env python3
"""Convert all intermediate serum profiles to fluctuating profiles.

Profiles A, B, and C have zero, one or two, and three varying antigens,
respectively. Existing A and C profiles remain unchanged. For B profiles,
additional antigens vary so the resulting C profile has three varying antigens.
The first sample keeps its value; later samples receive seeded synthetic values
that cross the positivity threshold. A single-sample profile changes label only.
Dates and other columns remain unchanged. Repeated runs are deterministic.

    PYTHONPATH=src python3 -m hla_data_model.fluctuate_serum_profiles
"""

from __future__ import annotations

import argparse
import csv
import random
from collections import Counter, defaultdict
from collections.abc import Sequence
from pathlib import Path

DEFAULT_CSV_PATH = Path(__file__).resolve().parents[2] / "data" / "serum_test_history.csv"

ANTIGENS = ("B12", "B13", "DR53", "DR51", "DQ10")
CONSTANT, INTERMEDIATE, FLUCTUATING = "A", "B", "C"
# A fluctuating profile has three varying antigens.
FLUCTUATING_VARYING_ANTIGENS = 3
POSITIVE_THRESHOLD = 500  # `*_output` is 1 at or above this threshold (backend mirror)
MAX_VALUE = 9999
POSITIVE_SHARE = 0.5  # Share of values drawn above the threshold.

Row = dict[str, str]


def varying_antigens(rows: Sequence[Row]) -> list[str]:
    """Antigens whose value changes from one sample to another, in the order of ANTIGENS."""
    return [name for name in ANTIGENS if len({row[name] for row in rows}) > 1]


def profile_counts(rows: Sequence[Row]) -> Counter[str]:
    """The number of patients per profile (each patient has a single profile)."""
    return Counter({profile: 0 for profile in (CONSTANT, INTERMEDIATE, FLUCTUATING)}) + Counter(
        {row["patient_id"]: row["profile"] for row in rows}.values()
    )


def draw_value(rng: random.Random, positive: bool) -> int:
    low, high = (POSITIVE_THRESHOLD, MAX_VALUE) if positive else (0, POSITIVE_THRESHOLD - 1)
    return rng.randint(low, high)


def fluctuating_values(patient_id: str, antigen: str, first_value: int, count: int) -> list[int]:
    """Return `count` values starting at `first_value` and crossing the threshold."""
    rng = random.Random(f"{patient_id}|{antigen}")
    values = [first_value]
    values += [draw_value(rng, rng.random() < POSITIVE_SHARE) for _ in range(count - 1)]
    sides = {value >= POSITIVE_THRESHOLD for value in values}
    if len(sides) == 1:  # Move the final value across the threshold if needed.
        values[-1] = draw_value(rng, positive=first_value < POSITIVE_THRESHOLD)
    return values


def fluctuate(rows: Sequence[Row]) -> tuple[list[Row], list[str]]:
    """Return updated rows and converted `patient_id` values in file order."""
    result = [dict(row) for row in rows]
    by_patient: dict[str, list[Row]] = defaultdict(list)
    for row in result:
        by_patient[row["patient_id"]].append(row)

    converted = []
    for patient_id, series in by_patient.items():
        if series[0]["profile"] != INTERMEDIATE:
            continue
        series.sort(key=lambda row: row["test_date"])
        missing = FLUCTUATING_VARYING_ANTIGENS - len(varying_antigens(series))
        steady = [name for name in ANTIGENS if name not in varying_antigens(series)]
        if len(series) > 1:
            for antigen in steady[: max(missing, 0)]:
                values = fluctuating_values(patient_id, antigen, int(series[0][antigen]), len(series))
                for row, value in zip(series, values):
                    row[antigen] = str(value)
                    row[f"{antigen}_output"] = str(int(value >= POSITIVE_THRESHOLD))
        for row in series:
            row["profile"] = FLUCTUATING
        converted.append(patient_id)
    return result, converted


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV_PATH)
    args = parser.parse_args(argv)

    with args.csv.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)

    result, converted = fluctuate(rows)
    if converted:
        with args.csv.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()
            writer.writerows(result)

    counts = profile_counts(result)
    print(f"{len(converted)} patients passés de B à C")
    print(f"profils : A={counts[CONSTANT]} B={counts[INTERMEDIATE]} C={counts[FLUCTUATING]}")


if __name__ == "__main__":
    main()
