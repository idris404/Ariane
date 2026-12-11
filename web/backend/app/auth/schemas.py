from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.constants.auth import PASSWORD_MAX_LENGTH


class LoginRequest(BaseModel):
    """Login input. Minimum length applies only when creating a password. The maximum length prevents a giant password from being used to saturate the CPU (Argon2)."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1, max_length=PASSWORD_MAX_LENGTH)
