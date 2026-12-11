class AppError(Exception):
    """Basis of business errors. Their conversion to HTTP code is done in `main.py`."""


class SeedError(AppError):
    """The CSV to be ingested is unusable. The message never contains a file value."""
