import uuid

from fastapi.security import OAuth2PasswordRequestForm
from fastapi_users import BaseUserManager, UUIDIDMixin

from app.users.entity import User


class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    """User business logic: registration, authentication, updating.

    Dependencies (database adapter, hasher) arrive through the constructor.
    The password is validated by the schemas (`UserCreate`, `UserUpdate`).

    Password reset and email verification are disabled; they require for an email sending provider and two secrets
    (`reset_password_token_secret`, `verification_token_secret`) to add here."""

    async def authenticate_with_email(self, email: str, password: str) -> User | None:
        """Returns the user if the email and password are correct, otherwise `None`.

        Same guarantees as `authenticate` from FastAPI Users: a dummy hash is executed when
        the email is unknown (no difference in response time), and the hash is recalculated if its
        settings have changed. `authenticate` expects an OAuth2 form, hence the adaptation here."""
        credentials = OAuth2PasswordRequestForm(username=email, password=password)
        return await self.authenticate(credentials)
