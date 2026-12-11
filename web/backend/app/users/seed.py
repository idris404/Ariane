"""Seed the local demo account from web/.env.

`SEED_USER_EMAIL` and `SEED_USER_PASSWORD` configure this stage. UserManager
hashes the password with Argon2id. An existing account is left unchanged.
"""

from dataclasses import dataclass

from fastapi_users.exceptions import UserAlreadyExists
from pydantic import SecretStr, ValidationError

from app.constants.seed import (
    SEED_USER_ENV_ERROR,
    SEED_USER_IS_SUPERUSER,
    SEED_USER_IS_VERIFIED,
)
from app.core.config import SeedSettings
from app.core.exceptions import SeedError
from app.users.schemas import UserCreate
from app.users.services import UserManager


@dataclass(frozen=True)
class DemoUser:
    email: str
    password: SecretStr  # hidden in `repr`: never in a log or trace


@dataclass(frozen=True)
class UserSeedReport:
    created: bool  # False: the account already existed


def load_demo_user() -> DemoUser:
    """Reads the demo account into the environment (web/.env).

    An absent or invalid value becomes a `SeedError` with a fixed message: validation error
    from Pydantic quotes the value received, therefore the password, and must not go back to the terminal."""
    try:
        settings = SeedSettings()  # type: ignore[call-arg] # fields come from the environment
    except ValidationError:
        raise SeedError(SEED_USER_ENV_ERROR) from None
    return DemoUser(settings.seed_user_email, settings.seed_user_password)


async def seed_users(users: UserManager, demo_user: DemoUser) -> UserSeedReport:
    payload = UserCreate(
        email=demo_user.email,
        password=demo_user.password.get_secret_value(),
        is_superuser=SEED_USER_IS_SUPERUSER,
        is_verified=SEED_USER_IS_VERIFIED,
    )
    try:
        # `safe=False`: only way to set is_superuser / is_verified. Reserved for this seed, whose
        # rights come from `constants/`, never from a query.
        await users.create(payload, safe=False)
    except UserAlreadyExists:
        return UserSeedReport(created=False)
    return UserSeedReport(created=True)
