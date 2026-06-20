from datetime import datetime
from typing import Optional
from sqlmodel import Field
from uuid import UUID, uuid4
from models.base import BaseSQLModel


class Booking(BaseSQLModel, table=True):
    id: UUID = Field(
        default_factory=uuid4,
        description="The unique identifier of the booking",
        primary_key=True,
    )
    member_id: UUID = Field(
        ..., description="The unique identifier of the member", foreign_key="member.id"
    )
    inventory_item_id: UUID = Field(
        ...,
        description="The unique identifier of the inventory item",
        foreign_key="inventoryitem.id",
    )
    booked_at: datetime = Field(
        ...,
        description="The date and time when the booking was made",
    )
    cancelled_at: Optional[datetime] = Field(
        default=None,
        description="The date and time when the booking was cancelled, if applicable",
    )

    @classmethod
    def from_csv_row(cls, row: dict) -> "Booking":
        return cls(
            id=UUID(row["id"]) if row.get("id") else uuid4(),
            member_id=UUID(row["member_id"]),
            inventory_item_id=UUID(row["inventory_item_id"]),
            booked_at=datetime.fromisoformat(row["booked_at"]),
        )
