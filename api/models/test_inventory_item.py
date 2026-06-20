import pytest
from uuid import UUID
from pydantic import ValidationError
from models.inventory_item import InventoryItem

ITEM_ID = "22222222-2222-2222-2222-222222222222"


def make_row(**overrides) -> dict:
    return {
        "description": "A nice item",
        "remaining_count": "3",
        "expiration_date": "19/11/2030",
        **overrides,
    }


VALID_ROWS = [
    make_row(
        id="",
        description="Bali trip",
        remaining_count="5",
        expiration_date="19/11/2030",
    ),
    make_row(
        id=ITEM_ID,
        description="Madeira trip",
        remaining_count="4",
        expiration_date="20/11/2030",
    ),
    make_row(
        description="Paris trip", remaining_count="3", expiration_date="21/11/2030"
    ),
    make_row(
        description="F1 stage",
        remaining_count="2",
        expiration_date="2031-01-01T00:00:00",
    ),
    make_row(
        description="Safari", remaining_count="1", expiration_date="2031-06-15T00:00:00"
    ),
]


def test_valid_rows():
    items = [InventoryItem.from_csv_row(row) for row in VALID_ROWS]
    assert len(items) == 5
    assert all(isinstance(i.id, UUID) for i in items)
    # explicit id is preserved
    assert items[1].id == UUID(ITEM_ID)
    # slash format parsed correctly
    assert items[0].expires_at.year == 2030
    assert items[0].expires_at.month == 11
    assert items[0].expires_at.day == 19
    # iso format parsed correctly
    assert items[3].expires_at.year == 2031


def test_negative_remaining_count_raises():
    with pytest.raises(ValidationError):
        InventoryItem.from_csv_row(make_row(remaining_count="-5"))


def test_bad_expiration_date_raises():
    with pytest.raises(ValueError):
        InventoryItem.from_csv_row(make_row(expiration_date="not-a-date"))
