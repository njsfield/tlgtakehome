from datetime import datetime
from sqlmodel import Field
from uuid import UUID, uuid4

from models.base import BaseSQLModel


class InventoryItem(BaseSQLModel, table=True):
    id: UUID = Field(
        default_factory=uuid4,
        description="The unique identifier of the inventory item",
        primary_key=True,
    )
    title: str = Field(..., description="The title of the inventory item")
    description: str = Field(..., description="The description of the inventory item")
    remaining_count: int = Field(
        ..., description="The remaining count of the inventory item in stock", ge=0
    )
    expires_at: datetime = Field(
        ...,
        description="The expiration date of the inventory item",
    )

    @classmethod
    def from_csv_row(cls, row: dict) -> "InventoryItem":
        return cls.model_validate(
            {
                "id": UUID(row["id"]) if row.get("id") else uuid4(),
                "title": row["title"],
                "description": row["description"],
                "remaining_count": int(row["remaining_count"]),
                "expires_at": datetime.strptime(row["expiration_date"], "%d/%m/%Y")
                if "/" in row["expiration_date"]
                else datetime.fromisoformat(row["expiration_date"]),
            }
        )
