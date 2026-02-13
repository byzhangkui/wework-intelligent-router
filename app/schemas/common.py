from typing import Any, Generic, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class MessageResponse(BaseModel):
    """Common message response."""

    code: int = 0
    message: str = "success"
    data: Any = None


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated list response."""

    code: int = 0
    message: str = "success"
    data: list[T] = []
    total: int = 0
    page: int = 1
    page_size: int = 20
