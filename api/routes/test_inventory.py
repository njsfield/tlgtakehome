from datetime import datetime, timezone, timedelta

from fastapi.testclient import TestClient
from sqlmodel import Session

from models.inventory_item import InventoryItem


def make_item(
    session: Session,
    remaining_count: int = 5,
    description: str = "Bali trip",
    expired: bool = False,
) -> InventoryItem:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    expires_at = now - timedelta(days=1) if expired else now + timedelta(days=365)
    item = InventoryItem(
        title="Bali",
        description=description,
        remaining_count=remaining_count,
        expires_at=expires_at,
    )
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


def test_get_inventory_empty(client: TestClient):
    res = client.get("/inventory")
    assert res.status_code == 200
    assert res.json()["items"] == []


def test_get_inventory_returns_available(client: TestClient, session: Session):
    make_item(session, remaining_count=3, description="Bali trip")
    make_item(session, remaining_count=1, description="Madeira trip")

    res = client.get("/inventory")

    assert res.status_code == 200
    assert len(res.json()["items"]) == 2


def test_get_inventory_excludes_out_of_stock(client: TestClient, session: Session):
    make_item(session, remaining_count=2, description="Bali trip")
    make_item(session, remaining_count=0, description="Sold out trip")

    res = client.get("/inventory")

    assert res.status_code == 200
    data = res.json()["items"]
    assert len(data) == 1
    assert data[0]["description"] == "Bali trip"


def test_get_inventory_excludes_expired(client: TestClient, session: Session):
    make_item(session, remaining_count=3, description="Active trip")
    make_item(session, remaining_count=2, description="Expired trip", expired=True)

    res = client.get("/inventory")

    assert res.status_code == 200
    data = res.json()["items"]
    assert len(data) == 1
    assert data[0]["description"] == "Active trip"
