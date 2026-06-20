from datetime import datetime, timezone, timedelta
from uuid import uuid4

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from models.member import Member
from models.inventory_item import InventoryItem
from models.booking import Booking


async def make_member(session: AsyncSession, booking_count: int = 0) -> Member:
    member = Member(
        first_name="Alice",
        last_name="Smith",
        joined_at=datetime(2024, 1, 1),
        booking_count=booking_count,
    )
    session.add(member)
    await session.commit()
    await session.refresh(member)
    return member


async def make_item(
    session: AsyncSession, remaining_count: int = 5, expired: bool = False
) -> InventoryItem:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    expires_at = now - timedelta(days=1) if expired else now + timedelta(days=365)
    item = InventoryItem(
        title="Bali",
        description="Bali trip",
        remaining_count=remaining_count,
        expires_at=expires_at,
    )
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


async def make_booking(session: AsyncSession, member: Member, item: InventoryItem) -> Booking:
    booking = Booking(
        member_id=member.id,
        inventory_item_id=item.id,
        booked_at=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    session.add(booking)
    await session.commit()
    await session.refresh(booking)
    return booking


# ---------------------------------------------------------------------------
# POST /book
# ---------------------------------------------------------------------------


async def test_book_success(client: AsyncClient, session: AsyncSession):
    member = await make_member(session)
    item = await make_item(session)

    res = await client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(item.id)}
    )

    assert res.status_code == 201
    await session.refresh(member)
    await session.refresh(item)
    assert member.booking_count == 1
    assert item.remaining_count == 4


async def test_book_member_not_found(client: AsyncClient):
    res = await client.post(
        "/book", json={"member_id": str(uuid4()), "inventory_item_id": str(uuid4())}
    )
    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "MEMBER_NOT_FOUND"


async def test_book_member_limit_reached(client: AsyncClient, session: AsyncSession):
    member = await make_member(session, booking_count=2)
    item = await make_item(session)

    res = await client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(item.id)}
    )

    assert res.status_code == 409
    assert res.json()["detail"]["code"] == "MEMBER_BOOKING_LIMIT_REACHED"


async def test_book_inventory_item_not_found(client: AsyncClient, session: AsyncSession):
    member = await make_member(session)

    res = await client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(uuid4())}
    )

    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "INVENTORY_ITEM_NOT_FOUND"


async def test_book_out_of_stock(client: AsyncClient, session: AsyncSession):
    member = await make_member(session)
    item = await make_item(session, remaining_count=0)

    res = await client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(item.id)}
    )

    assert res.status_code == 409
    assert res.json()["detail"]["code"] == "INVENTORY_ITEM_OUT_OF_STOCK"


async def test_book_expired_item(client: AsyncClient, session: AsyncSession):
    member = await make_member(session)
    item = await make_item(session, expired=True)

    res = await client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(item.id)}
    )

    assert res.status_code == 409
    assert res.json()["detail"]["code"] == "INVENTORY_ITEM_EXPIRED"


# ---------------------------------------------------------------------------
# GET /bookings
# ---------------------------------------------------------------------------


async def test_get_bookings_success(client: AsyncClient, session: AsyncSession):
    member = await make_member(session)
    item = await make_item(session)
    await make_booking(session, member, item)

    res = await client.get("/bookings", params={"member_id": str(member.id)})

    assert res.status_code == 200
    data = res.json()["items"]
    assert len(data) == 1
    assert data[0]["member_id"] == str(member.id)


async def test_get_bookings_member_not_found(client: AsyncClient):
    res = await client.get("/bookings", params={"member_id": str(uuid4())})
    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "MEMBER_NOT_FOUND"


async def test_get_bookings_empty(client: AsyncClient, session: AsyncSession):
    member = await make_member(session)
    res = await client.get("/bookings", params={"member_id": str(member.id)})
    assert res.status_code == 200
    assert res.json()["items"] == []


# ---------------------------------------------------------------------------
# POST /cancel
# ---------------------------------------------------------------------------


async def test_cancel_success(client: AsyncClient, session: AsyncSession):
    member = await make_member(session, booking_count=1)
    item = await make_item(session, remaining_count=4)
    booking = await make_booking(session, member, item)

    res = await client.post(
        "/cancel", json={"booking_id": str(booking.id), "member_id": str(member.id)}
    )

    assert res.status_code == 200
    assert res.json()["cancelled"] is True
    await session.refresh(member)
    await session.refresh(item)
    await session.refresh(booking)
    assert member.booking_count == 0
    assert item.remaining_count == 5
    assert booking.cancelled_at is not None


async def test_cancel_already_cancelled(client: AsyncClient, session: AsyncSession):
    member = await make_member(session, booking_count=1)
    item = await make_item(session)
    booking = await make_booking(session, member, item)

    await client.post(
        "/cancel", json={"booking_id": str(booking.id), "member_id": str(member.id)}
    )
    res = await client.post(
        "/cancel", json={"booking_id": str(booking.id), "member_id": str(member.id)}
    )

    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "BOOKING_NOT_FOUND"


async def test_cancelled_booking_excluded_from_get_bookings(client: AsyncClient, session: AsyncSession):
    member = await make_member(session, booking_count=1)
    item = await make_item(session)
    booking = await make_booking(session, member, item)

    await client.post(
        "/cancel", json={"booking_id": str(booking.id), "member_id": str(member.id)}
    )
    res = await client.get("/bookings", params={"member_id": str(member.id)})

    assert res.status_code == 200
    assert res.json()["items"] == []


async def test_cancel_not_found(client: AsyncClient):
    res = await client.post(
        "/cancel", json={"booking_id": str(uuid4()), "member_id": str(uuid4())}
    )
    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "BOOKING_NOT_FOUND"


async def test_cancel_wrong_member(client: AsyncClient, session: AsyncSession):
    member = await make_member(session, booking_count=1)
    other_member = await make_member(session)
    item = await make_item(session)
    booking = await make_booking(session, member, item)

    res = await client.post(
        "/cancel",
        json={"booking_id": str(booking.id), "member_id": str(other_member.id)},
    )

    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "BOOKING_NOT_FOUND"
