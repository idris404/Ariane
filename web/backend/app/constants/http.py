from typing import Final

DEFAULT_FRONTEND_URL: Final = "http://localhost:5173"

# All business routes are served under /api/<version>. A new version
# major adds its constant and its router in main.py, without changing earlier versions.
API_PREFIX: Final = "/api"
API_VERSION_V1: Final = "v1"
API_V1_PREFIX: Final = f"{API_PREFIX}/{API_VERSION_V1}"

CORS_ALLOWED_METHODS: Final = ("GET", "POST", "PATCH", "DELETE")
CORS_ALLOWED_HEADERS: Final = ("Content-Type",)
