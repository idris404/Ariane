from collections.abc import Mapping, Sequence

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.patient_history.entity import PatientHistory


class PatientHistoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_many_ignoring_existing(self, values: Sequence[Mapping[str, object]]) -> int:
        """Inserts events whose id is missing; returns the number actually inserted.

        Their `patient_id` must be that of an existing patient (foreign key)."""
        result = await self._session.execute(
            insert(PatientHistory).values(list(values)).on_conflict_do_nothing()
        )
        return result.rowcount
