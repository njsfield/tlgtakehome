from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from models.member import Member
from db.db import get_session

router = APIRouter(tags=["member"])


@router.get("/members")
async def read_members(session: Session = Depends(get_session)):
    statement = select(Member)
    members = session.exec(statement).all()
    return members
