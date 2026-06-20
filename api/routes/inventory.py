from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from db.db import get_session
from models.inventory_item import InventoryItem

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("/")
async def read_inventory(session: Session = Depends(get_session)):
    statement = select(InventoryItem).where(InventoryItem.remaining_count > 0)
    inventory_items = session.exec(statement).all()
    return inventory_items
