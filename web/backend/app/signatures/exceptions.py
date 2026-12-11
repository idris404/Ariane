from app.core.exceptions import AppError


class PatientAlreadySignedError(AppError):
    """Tthe patient record already has a signature."""
