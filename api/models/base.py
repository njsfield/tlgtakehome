from sqlmodel import Field, SQLModel
from uuid import UUID, uuid4


class BaseSQLModel(SQLModel):
    id: UUID = Field(
        default_factory=uuid4, description="The unique identifier of the entity"
    )

    @classmethod
    def from_csv_row(cls, row: dict) -> "BaseSQLModel":
        raise NotImplementedError
