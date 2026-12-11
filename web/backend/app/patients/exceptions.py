from app.core.exceptions import AppError


class PatientNotFoundError(AppError):
    """No patient has this identifier."""
