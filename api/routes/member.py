import base64
import json
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, col, or_, and_
from models.member import Member
from db.db import get_session
from routes.responses import PaginatedResponse

router = APIRouter(tags=["member"])


def encode_member_cursor(last_name: str, id: UUID) -> str:
    payload = json.dumps({"ln": last_name, "id": str(id)})
    return base64.urlsafe_b64encode(payload.encode()).decode()


def decode_member_cursor(cursor: str) -> tuple[str, UUID]:
    payload = json.loads(base64.urlsafe_b64decode(cursor.encode()).decode())
    return payload["ln"], UUID(payload["id"])


@router.get("/members", response_model=PaginatedResponse[Member])
async def read_members(
    cursor: Optional[str] = None,
    limit: int = 50,
    session: AsyncSession = Depends(get_session),
):
    stmt = select(Member).order_by(Member.last_name, col(Member.id)).limit(limit + 1)
    if cursor:
        last_name_cursor, id_cursor = decode_member_cursor(cursor)
        stmt = (
            select(Member)
            .where(
                or_(
                    Member.last_name > last_name_cursor,
                    and_(
                        Member.last_name == last_name_cursor,
                        Member.id > id_cursor,
                    ),
                )
            )
            .order_by(Member.last_name, col(Member.id))
            .limit(limit + 1)
        )
    result = await session.exec(stmt)
    members = list(result.all())
    next_cursor = None
    if len(members) > limit:
        members = members[:limit]
        next_cursor = encode_member_cursor(members[-1].last_name, members[-1].id)
    return PaginatedResponse(items=members, next_cursor=next_cursor)
