from datetime import datetime, timezone
from enum import StrEnum
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, col
from db.db import get_session
from models.booking import Booking
from models.inventory_item import InventoryItem
from models.member import Member
from routes.responses import PaginatedResponse
from settings import settings


def encode_dt_cursor(dt: datetime) -> str:
    return dt.isoformat()


def decode_dt_cursor(cursor: str) -> datetime:
    return datetime.fromisoformat(cursor)


class BookResponse(BaseModel):
    id: UUID


class CancelResponse(BaseModel):
    cancelled: bool


router = APIRouter(tags=["booking"])


class BookingErrorCode(StrEnum):
    MEMBER_NOT_FOUND = "MEMBER_NOT_FOUND"
    MEMBER_BOOKING_LIMIT_REACHED = "MEMBER_BOOKING_LIMIT_REACHED"
    INVENTORY_ITEM_NOT_FOUND = "INVENTORY_ITEM_NOT_FOUND"
    INVENTORY_ITEM_OUT_OF_STOCK = "INVENTORY_ITEM_OUT_OF_STOCK"
    INVENTORY_ITEM_EXPIRED = "INVENTORY_ITEM_EXPIRED"
    BOOKING_NOT_FOUND = "BOOKING_NOT_FOUND"


class BookRequest(BaseModel):
    member_id: UUID
    inventory_item_id: UUID


def get_max_bookings() -> int:
    return settings.max_bookings


@router.post("/book", status_code=201, response_model=BookResponse)
async def book(
    body: BookRequest,
    session: AsyncSession = Depends(get_session),
    max_bookings: int = Depends(get_max_bookings),
):
    result = await session.exec(
        select(Member).where(Member.id == body.member_id).with_for_update()
    )
    member = result.first()
    if member is None:
        raise HTTPException(
            status_code=404, detail={"code": BookingErrorCode.MEMBER_NOT_FOUND}
        )

    if member.booking_count >= max_bookings:
        raise HTTPException(
            status_code=409,
            detail={"code": BookingErrorCode.MEMBER_BOOKING_LIMIT_REACHED},
        )

    result = await session.exec(
        select(InventoryItem)
        .where(InventoryItem.id == body.inventory_item_id)
        .with_for_update()
    )
    item = result.first()
    if item is None:
        raise HTTPException(
            status_code=404, detail={"code": BookingErrorCode.INVENTORY_ITEM_NOT_FOUND}
        )

    if item.remaining_count <= 0:
        raise HTTPException(
            status_code=409,
            detail={"code": BookingErrorCode.INVENTORY_ITEM_OUT_OF_STOCK},
        )

    if item.expires_at < datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(
            status_code=409, detail={"code": BookingErrorCode.INVENTORY_ITEM_EXPIRED}
        )

    booking = Booking(
        member_id=body.member_id,
        inventory_item_id=body.inventory_item_id,
        booked_at=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    session.add(booking)

    member.booking_count += 1
    item.remaining_count -= 1
    session.add(member)
    session.add(item)

    await session.commit()
    await session.refresh(booking)
    return BookResponse(id=booking.id)


@router.get("/bookings", response_model=PaginatedResponse[Booking])
async def get_bookings(
    member_id: UUID,
    cursor: Optional[str] = None,
    limit: int = 50,
    session: AsyncSession = Depends(get_session),
):
    member = await session.get(Member, member_id)
    if member is None:
        raise HTTPException(
            status_code=404, detail={"code": BookingErrorCode.MEMBER_NOT_FOUND}
        )

    base_where = [Booking.member_id == member_id, Booking.cancelled_at == None]  # noqa: E711
    stmt = (
        select(Booking)
        .where(*base_where)
        .order_by(col(Booking.booked_at).desc())
        .limit(limit + 1)
    )
    if cursor:
        cursor_dt = decode_dt_cursor(cursor)
        stmt = (
            select(Booking)
            .where(*base_where, Booking.booked_at < cursor_dt)
            .order_by(col(Booking.booked_at).desc())
            .limit(limit + 1)
        )
    result = await session.exec(stmt)
    bookings = list(result.all())
    next_cursor = None
    if len(bookings) > limit:
        bookings = bookings[:limit]
        next_cursor = encode_dt_cursor(bookings[-1].booked_at)
    return PaginatedResponse(items=bookings, next_cursor=next_cursor)


class CancelRequest(BaseModel):
    booking_id: UUID
    member_id: UUID


@router.post("/cancel", status_code=200, response_model=CancelResponse)
async def cancel(body: CancelRequest, session: AsyncSession = Depends(get_session)):
    result = await session.exec(
        select(Booking).where(
            Booking.id == body.booking_id,
            Booking.member_id == body.member_id,
            Booking.cancelled_at == None,  # noqa: E711
        )
    )
    booking = result.first()
    if booking is None:
        raise HTTPException(
            status_code=404, detail={"code": BookingErrorCode.BOOKING_NOT_FOUND}
        )

    booking.cancelled_at = datetime.now(timezone.utc).replace(tzinfo=None)
    session.add(booking)

    item = await session.get(InventoryItem, booking.inventory_item_id)
    member = await session.get(Member, booking.member_id)

    if item is not None:
        item.remaining_count += 1
        session.add(item)

    if member is not None and member.booking_count > 0:
        member.booking_count -= 1
        session.add(member)

    await session.commit()
    return CancelResponse(cancelled=True)
