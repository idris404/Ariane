import csv
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

from app.constants.seed import FIRST_CSV_DATA_LINE


def read_csv_rows(
    csv_path: Path, check_headers: Callable[[Sequence[str]], None]
) -> Iterator[tuple[int, dict[str, str]]]:
    """Yield `(file line number, row)` while reading the CSV.

    The file is very large and has tens of thousands of lines: never all in
    memory. `check_headers` receives the header and throws if an expected column is missing."""
    with csv_path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        check_headers(reader.fieldnames or [])
        yield from enumerate(reader, start=FIRST_CSV_DATA_LINE)
