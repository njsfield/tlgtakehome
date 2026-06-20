from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from db.db import get_session
from models.inventory_item import InventoryItem
from routes.pagination import encode_cursor, decode_cursor
from routes.responses import PaginatedResponse

router = APIRouter(tags=["inventory"])


@router.get("/inventory", response_model=PaginatedResponse[InventoryItem])
async def read_inventory(
    cursor: Optional[str] = None,
    limit: int = 50,
    session: AsyncSession = Depends(get_session),
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    conditions = [
        InventoryItem.remaining_count > 0,
        InventoryItem.expires_at > now,
    ]
    if cursor:
        conditions.append(InventoryItem.id > decode_cursor(cursor))

    stmt = (
        select(InventoryItem)
        .where(*conditions)
        .order_by(InventoryItem.title)
        .limit(limit + 1)
    )
    result = await session.exec(stmt)
    items = list(result.all())
    next_cursor = None
    if len(items) > limit:
        items = items[:limit]
        next_cursor = encode_cursor(items[-1].id)
    return PaginatedResponse(items=items, next_cursor=next_cursor)
