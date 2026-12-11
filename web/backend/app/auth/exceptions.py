from app.core.exceptions import AppError


class InvalidCredentialsError(AppError):
    """An unknown email, wrong password or disabled account: deliberately indistinguishable."""
