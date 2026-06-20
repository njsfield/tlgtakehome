from datetime import datetime, timezone, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlmodel import Session

from models.member import Member
from models.inventory_item import InventoryItem
from models.booking import Booking


def make_member(session: Session, booking_count: int = 0) -> Member:
    member = Member(
        first_name="Alice",
        last_name="Smith",
        joined_at=datetime(2024, 1, 1),
        booking_count=booking_count,
    )
    session.add(member)
    session.commit()
    session.refresh(member)
    return member


def make_item(
    session: Session, remaining_count: int = 5, expired: bool = False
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
    session.commit()
    session.refresh(item)
    return item


def make_booking(session: Session, member: Member, item: InventoryItem) -> Booking:
    booking = Booking(
        member_id=member.id,
        inventory_item_id=item.id,
        booked_at=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    session.add(booking)
    session.commit()
    session.refresh(booking)
    return booking


# ---------------------------------------------------------------------------
# POST /book
# ---------------------------------------------------------------------------


def test_book_success(client: TestClient, session: Session):
    member = make_member(session)
    item = make_item(session)

    res = client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(item.id)}
    )

    assert res.status_code == 201
    session.refresh(member)
    session.refresh(item)
    assert member.booking_count == 1
    assert item.remaining_count == 4


def test_book_member_not_found(client: TestClient):
    res = client.post(
        "/book", json={"member_id": str(uuid4()), "inventory_item_id": str(uuid4())}
    )
    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "MEMBER_NOT_FOUND"


def test_book_member_limit_reached(client: TestClient, session: Session):
    member = make_member(session, booking_count=2)
    item = make_item(session)

    res = client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(item.id)}
    )

    assert res.status_code == 409
    assert res.json()["detail"]["code"] == "MEMBER_BOOKING_LIMIT_REACHED"


def test_book_inventory_item_not_found(client: TestClient, session: Session):
    member = make_member(session)

    res = client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(uuid4())}
    )

    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "INVENTORY_ITEM_NOT_FOUND"


def test_book_out_of_stock(client: TestClient, session: Session):
    member = make_member(session)
    item = make_item(session, remaining_count=0)

    res = client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(item.id)}
    )

    assert res.status_code == 409
    assert res.json()["detail"]["code"] == "INVENTORY_ITEM_OUT_OF_STOCK"


def test_book_expired_item(client: TestClient, session: Session):
    member = make_member(session)
    item = make_item(session, expired=True)

    res = client.post(
        "/book", json={"member_id": str(member.id), "inventory_item_id": str(item.id)}
    )

    assert res.status_code == 409
    assert res.json()["detail"]["code"] == "INVENTORY_ITEM_EXPIRED"


# ---------------------------------------------------------------------------
# GET /bookings
# ---------------------------------------------------------------------------


def test_get_bookings_success(client: TestClient, session: Session):
    member = make_member(session)
    item = make_item(session)
    make_booking(session, member, item)

    res = client.get("/bookings", params={"member_id": str(member.id)})

    assert res.status_code == 200
    data = res.json()["items"]
    assert len(data) == 1
    assert data[0]["member_id"] == str(member.id)


def test_get_bookings_member_not_found(client: TestClient):
    res = client.get("/bookings", params={"member_id": str(uuid4())})
    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "MEMBER_NOT_FOUND"


def test_get_bookings_empty(client: TestClient, session: Session):
    member = make_member(session)
    res = client.get("/bookings", params={"member_id": str(member.id)})
    assert res.status_code == 200
    assert res.json()["items"] == []


# ---------------------------------------------------------------------------
# POST /cancel
# ---------------------------------------------------------------------------


def test_cancel_success(client: TestClient, session: Session):
    member = make_member(session, booking_count=1)
    item = make_item(session, remaining_count=4)
    booking = make_booking(session, member, item)

    res = client.post(
        "/cancel", json={"booking_id": str(booking.id), "member_id": str(member.id)}
    )

    assert res.status_code == 200
    assert res.json()["cancelled"] is True
    session.refresh(member)
    session.refresh(item)
    assert member.booking_count == 0
    assert item.remaining_count == 5


def test_cancel_not_found(client: TestClient):
    res = client.post(
        "/cancel", json={"booking_id": str(uuid4()), "member_id": str(uuid4())}
    )
    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "BOOKING_NOT_FOUND"


def test_cancel_wrong_member(client: TestClient, session: Session):
    member = make_member(session, booking_count=1)
    other_member = make_member(session)
    item = make_item(session)
    booking = make_booking(session, member, item)

    res = client.post(
        "/cancel",
        json={"booking_id": str(booking.id), "member_id": str(other_member.id)},
    )

    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "BOOKING_NOT_FOUND"
