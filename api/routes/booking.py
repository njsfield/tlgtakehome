from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session
from db.db import get_session
from models.booking import Booking
from models.inventory_item import InventoryItem
from models.member import Member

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
    # Modifiable to fetch the max bookings from a config, env variable, or database if needed.
    return 2


@router.post("/book", status_code=201)
async def book(
    body: BookRequest,
    session: Session = Depends(get_session),
    max_bookings: int = Depends(get_max_bookings),
):
    member = session.get(Member, body.member_id)
    if member is None:
        raise HTTPException(
            status_code=404, detail={"code": BookingErrorCode.MEMBER_NOT_FOUND}
        )

    if member.booking_count >= max_bookings:
        raise HTTPException(
            status_code=409,
            detail={"code": BookingErrorCode.MEMBER_BOOKING_LIMIT_REACHED},
        )

    item = session.get(InventoryItem, body.inventory_item_id)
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

    session.commit()
    session.refresh(booking)
    return booking.id


@router.get("/bookings")
async def get_bookings(member_id: UUID, session: Session = Depends(get_session)):
    member = session.get(Member, member_id)
    if member is None:
        raise HTTPException(
            status_code=404, detail={"code": BookingErrorCode.MEMBER_NOT_FOUND}
        )

    from sqlmodel import select

    bookings = session.exec(select(Booking).where(Booking.member_id == member_id)).all()
    return bookings


class CancelRequest(BaseModel):
    booking_id: UUID
    member_id: UUID


@router.post("/cancel", status_code=200)
async def cancel(body: CancelRequest, session: Session = Depends(get_session)):
    booking = session.get(Booking, body.booking_id)
    if booking is None or booking.member_id != body.member_id:
        raise HTTPException(
            status_code=404, detail={"code": BookingErrorCode.BOOKING_NOT_FOUND}
        )

    item = session.get(InventoryItem, booking.inventory_item_id)
    member = session.get(Member, booking.member_id)

    session.delete(booking)

    if item is not None:
        item.remaining_count += 1
        session.add(item)

    if member is not None and member.booking_count > 0:
        member.booking_count -= 1
        session.add(member)

    session.commit()
    return {"cancelled": True}
