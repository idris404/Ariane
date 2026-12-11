import uuid
from typing import Protocol

from app.auth.exceptions import InvalidCredentialsError
from app.users.entity import User
from app.users.services import UserManager


class SessionIssuer(Protocol):
    """Interface for opening a user session."""

    async def write_token(self, user: User) -> str: ...


class UserSessionRevoker(Protocol):
    """Interface for deleting all user sessions."""

    async def delete_all_for_user(self, user_id: uuid.UUID) -> None: ...


class AuthService:
    """Login: Verifies credentials and logs in.

    Sending the token to the client (cookie) is the responsibility of the router."""

    def __init__(self, users: UserManager, sessions: SessionIssuer) -> None:
        self._users = users
        self._sessions = sessions

    async def login(self, email: str, password: str) -> str:
        """Returns the token of the new session.

        Raises `InvalidCredentialsError` for unknown email, bad password or account
        disabled, without distinguishing these cases."""
        user = await self._users.authenticate_with_email(email, password)
        if user is None or not user.is_active:
            raise InvalidCredentialsError()
        return await self._sessions.write_token(user)


class SessionService:
    """Management of a user's open sessions.

    Disconnecting the current device goes through `POST /logout` (see `router.py`)."""

    def __init__(self, sessions: UserSessionRevoker) -> None:
        self._sessions = sessions

    async def logout_all(self, user_id: uuid.UUID) -> None:
        """Revokes all user sessions, on all their devices."""
        await self._sessions.delete_all_for_user(user_id)
