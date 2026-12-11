from typing import Final

# Mots de passe
PASSWORD_MIN_LENGTH: Final = 12
PASSWORD_MAX_LENGTH: Final = 256

# Argon2id hashing: 64 MiB of memory, 3 iterations, 4 parallel lanes
ARGON2_TIME_COST: Final = 3
ARGON2_MEMORY_COST_KIB: Final = 64 * 1024
ARGON2_PARALLELISM: Final = 4

# Session: opaque token stored in the database, transported by an HttpOnly cookie
SESSION_LIFETIME_SECONDS: Final = 7 * 24 * 60 * 60
SESSION_COOKIE_NAME: Final = "ariane_session"
SESSION_COOKIE_PATH: Final = "/"
SESSION_COOKIE_HTTPONLY: Final = True
SESSION_COOKIE_SAMESITE: Final = "lax"

# Error code returned at connection: the same for an unknown email, bad password
# or a disabled account (no account enumeration).
INVALID_CREDENTIALS_CODE: Final = "LOGIN_BAD_CREDENTIALS"

# Routes
AUTH_BACKEND_NAME: Final = "cookie"
AUTH_ROUTER_PREFIX: Final = "/auth"
AUTH_ROUTER_TAG: Final = "auth"
