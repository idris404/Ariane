from fastapi_users_db_sqlalchemy.access_token import SQLAlchemyBaseAccessTokenTableUUID

from app.core.database import Base


class AccessToken(SQLAlchemyBaseAccessTokenTableUUID, Base):
    """Table `accesstoken`: one row per open session (opaque token, user_id, created_at).

    Deleting the line revokes the session."""
