"""SQL search conditions shared by repositories: the input is text, not a pattern."""

from sqlalchemy import ColumnElement
from sqlalchemy.orm import InstrumentedAttribute

from app.constants.pagination import LIKE_ESCAPE_CHARACTER


def escape_like(value: str) -> str:
    """Neutralizes `%` and `_`: without this, “%” would match everything and “_” would match one character."""
    escape = LIKE_ESCAPE_CHARACTER
    return value.replace(escape, escape * 2).replace("%", f"{escape}%").replace("_", f"{escape}_")


def contains(column: InstrumentedAttribute, term: str) -> ColumnElement[bool]:
    """The column contains `term`, regardless of case."""
    return column.ilike(f"%{escape_like(term)}%", escape=LIKE_ESCAPE_CHARACTER)


def equals_ignoring_case(column: InstrumentedAttribute, value: str) -> ColumnElement[bool]:
    """The column is exactly `value`, regardless of case."""
    return column.ilike(escape_like(value), escape=LIKE_ESCAPE_CHARACTER)
