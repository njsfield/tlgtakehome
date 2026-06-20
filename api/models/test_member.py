import pytest
from uuid import UUID
from pydantic import ValidationError
from models.member import Member

MEMBER_ID = "11111111-1111-1111-1111-111111111111"


def make_row(**overrides) -> dict:
    return {
        "name": "Alice",
        "surname": "Smith",
        "booking_count": "2",
        "date_joined": "2024-03-15T09:00:00",
        **overrides,
    }


VALID_ROWS = [
    make_row(
        id="",
        name="Alice",
        surname="Smith",
        booking_count="2",
        date_joined="2024-01-01T00:00:00",
    ),
    make_row(
        id=MEMBER_ID,
        name="Bob",
        surname="Jones",
        booking_count="0",
        date_joined="2024-02-14T08:00:00",
    ),
    make_row(
        name=" Carol ",
        surname=" White ",
        booking_count="5",
        date_joined="2024-03-10T12:00:00",
    ),
    make_row(
        name="Dan",
        surname="Brown",
        booking_count="1",
        date_joined="2024-06-20T18:45:00",
    ),
    make_row(
        name="Eve",
        surname="Taylor",
        booking_count="10",
        date_joined="2025-01-01T00:00:00",
    ),
]


def test_valid_rows():
    members = [Member.from_csv_row(row) for row in VALID_ROWS]
    assert len(members) == 5
    assert all(isinstance(m.id, UUID) for m in members)
    # explicit id is preserved
    assert members[1].id == UUID(MEMBER_ID)
    # whitespace is stripped
    assert members[2].first_name == "Carol"
    assert members[2].last_name == "White"
    # missing id generates a new one
    assert members[0].id != UUID(MEMBER_ID)


def test_negative_booking_count_raises():
    with pytest.raises(ValidationError):
        Member.from_csv_row(make_row(booking_count="-1"))


def test_bad_date_joined_raises():
    with pytest.raises(ValueError):
        Member.from_csv_row(make_row(date_joined="not-a-date"))
