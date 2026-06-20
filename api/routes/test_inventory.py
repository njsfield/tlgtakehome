from datetime import datetime, timezone, timedelta

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from models.inventory_item import InventoryItem


async def make_item(
    session: AsyncSession,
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
    await session.commit()
    await session.refresh(item)
    return item


async def test_get_inventory_empty(client: AsyncClient):
    res = await client.get("/inventory")
    assert res.status_code == 200
    assert res.json()["items"] == []


async def test_get_inventory_returns_available(
    client: AsyncClient, session: AsyncSession
):
    await make_item(session, remaining_count=3, description="Bali trip")
    await make_item(session, remaining_count=1, description="Madeira trip")

    res = await client.get("/inventory")

    assert res.status_code == 200
    assert len(res.json()["items"]) == 2


async def test_get_inventory_excludes_out_of_stock(
    client: AsyncClient, session: AsyncSession
):
    await make_item(session, remaining_count=2, description="Bali trip")
    await make_item(session, remaining_count=0, description="Sold out trip")

    res = await client.get("/inventory")

    assert res.status_code == 200
    data = res.json()["items"]
    assert len(data) == 1
    assert data[0]["description"] == "Bali trip"


async def test_get_inventory_excludes_expired(
    client: AsyncClient, session: AsyncSession
):
    await make_item(session, remaining_count=3, description="Active trip")
    await make_item(
        session, remaining_count=2, description="Expired trip", expired=True
    )

    res = await client.get("/inventory")

    assert res.status_code == 200
    data = res.json()["items"]
    assert len(data) == 1
    assert data[0]["description"] == "Active trip"
