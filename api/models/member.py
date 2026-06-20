from pydantic import field_validator
from datetime import datetime
from sqlmodel import Field
from uuid import UUID, uuid4
from models.base import BaseSQLModel


class Member(BaseSQLModel, table=True):
    id: UUID = Field(
        default_factory=uuid4,
        description="The unique identifier of the member",
        primary_key=True,
    )
    first_name: str = Field(
        ...,
        description="The first name of the member",
    )
    last_name: str = Field(..., description="The last name of the member")

    joined_at: datetime = Field(
        ..., description="The date and time when the member joined"
    )
    booking_count: int = Field(
        ..., description="The number of bookings made by the member", ge=0
    )

    @field_validator("first_name", "last_name", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip() if isinstance(v, str) else v

    @classmethod
    def from_csv_row(cls, row: dict) -> "Member":
        return cls.model_validate(
            {
                "id": UUID(row["id"]) if row.get("id") else uuid4(),
                "first_name": row["name"],
                "last_name": row["surname"],
                "booking_count": int(row["booking_count"]),
                "joined_at": datetime.fromisoformat(row["date_joined"]),
            }
        )
