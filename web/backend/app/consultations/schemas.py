from pydantic import BaseModel, ConfigDict, Field

from app.constants.pagination import DEFAULT_PAGE, DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE


class ConsultQueueQuery(BaseModel):
    """Input: query params of the “To be consulted” queue (pagination only)."""

    # An unknown parameter (typo: `pagesize=`) is rejected instead of silently ignored.
    model_config = ConfigDict(extra="forbid")

    page: int = Field(default=DEFAULT_PAGE, ge=1)
    page_size: int = Field(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE)
