from typing import Generic, Optional, Sequence, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: Sequence[T]
    next_cursor: Optional[str] = None
