from datetime import datetime

from fastapi.testclient import TestClient
from sqlmodel import Session

from models.member import Member


def make_member(
    session: Session, first_name: str = "Alice", last_name: str = "Smith"
) -> Member:
    member = Member(
        first_name=first_name,
        last_name=last_name,
        joined_at=datetime(2024, 1, 1),
        booking_count=0,
    )
    session.add(member)
    session.commit()
    session.refresh(member)
    return member


def test_get_members_empty(client: TestClient):
    res = client.get("/members")
    assert res.status_code == 200
    assert res.json()["items"] == []


def test_get_members_returns_all(client: TestClient, session: Session):
    make_member(session, first_name="Alice", last_name="Smith")
    make_member(session, first_name="Bob", last_name="Jones")

    res = client.get("/members")

    assert res.status_code == 200
    assert len(res.json()["items"]) == 2
