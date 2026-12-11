import uuid

from fastapi_users_db_sqlalchemy.access_token import SQLAlchemyAccessTokenDatabase
from sqlalchemy import delete

from app.auth.entity import AccessToken


class AccessTokenRepository(SQLAlchemyAccessTokenDatabase[AccessToken]):
    """Access to sessions: the FastAPI Users adapter (reading, creating, deleting a
    token) supplemented by deleting all sessions of a user.

    Like the library adapter, each operation validates its transaction."""

    async def delete_all_for_user(self, user_id: uuid.UUID) -> None:
        await self.session.execute(
            delete(self.access_token_table).where(
                self.access_token_table.user_id == user_id
            )
        )
        await self.session.commit()
