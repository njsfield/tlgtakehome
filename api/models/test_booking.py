import pytest
from uuid import UUID
from models.booking import Booking

MEMBER_ID = "11111111-1111-1111-1111-111111111111"
ITEM_ID = "22222222-2222-2222-2222-222222222222"
BOOKING_ID = "33333333-3333-3333-3333-333333333333"


def make_row(**overrides) -> dict:
    return {
        "member_id": MEMBER_ID,
        "inventory_item_id": ITEM_ID,
        "booked_at": "2024-04-01T10:30:00",
        **overrides,
    }


VALID_ROWS = [
    make_row(id="", booked_at="2024-04-01T10:00:00"),
    make_row(id=BOOKING_ID, booked_at="2024-04-02T11:00:00"),
    make_row(booked_at="2024-04-03T12:00:00"),
    make_row(booked_at="2024-04-04T13:00:00"),
    make_row(booked_at="2024-04-05T14:00:00"),
]


def test_valid_rows():
    bookings = [Booking.from_csv_row(row) for row in VALID_ROWS]
    assert len(bookings) == 5
    assert all(isinstance(b.id, UUID) for b in bookings)
    # explicit id is preserved
    assert bookings[1].id == UUID(BOOKING_ID)
    assert all(b.member_id == UUID(MEMBER_ID) for b in bookings)
    assert all(b.inventory_item_id == UUID(ITEM_ID) for b in bookings)


def test_bad_member_id_raises():
    with pytest.raises(ValueError):
        Booking.from_csv_row(make_row(member_id="not-a-uuid"))


def test_bad_booked_at_raises():
    with pytest.raises(ValueError):
        Booking.from_csv_row(make_row(booked_at="not-a-date"))
