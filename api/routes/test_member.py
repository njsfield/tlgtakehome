from datetime import datetime

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from models.member import Member


async def make_member(
    session: AsyncSession, first_name: str = "Alice", last_name: str = "Smith"
) -> Member:
    member = Member(
        first_name=first_name,
        last_name=last_name,
        joined_at=datetime(2024, 1, 1),
        booking_count=0,
    )
    session.add(member)
    await session.commit()
    await session.refresh(member)
    return member


async def test_get_members_empty(client: AsyncClient):
    res = await client.get("/members")
    assert res.status_code == 200
    assert res.json()["items"] == []


async def test_get_members_returns_all(client: AsyncClient, session: AsyncSession):
    await make_member(session, first_name="Alice", last_name="Smith")
    await make_member(session, first_name="Bob", last_name="Jones")

    res = await client.get("/members")

    assert res.status_code == 200
    assert len(res.json()["items"]) == 2
