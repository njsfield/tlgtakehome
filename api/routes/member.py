from typing import Optional
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from models.member import Member
from db.db import get_session
from routes.pagination import encode_cursor, decode_cursor
from routes.responses import PaginatedResponse

router = APIRouter(tags=["member"])


@router.get("/members", response_model=PaginatedResponse[Member])
async def read_members(
    cursor: Optional[str] = None,
    limit: int = 10,
    session: Session = Depends(get_session),
):
    stmt = select(Member).order_by(Member.last_name).limit(limit + 1)
    if cursor:
        cursor_id = decode_cursor(cursor)
        stmt = (
            select(Member)
            .where(Member.id > cursor_id)
            .order_by(Member.last_name)
            .limit(limit + 1)
        )
    members = session.exec(stmt).all()
    next_cursor = None
    if len(members) > limit:
        members = members[:limit]
        next_cursor = encode_cursor(members[-1].id)
    return PaginatedResponse(items=members, next_cursor=next_cursor)
