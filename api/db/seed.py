import csv
import argparse
from models.base import BaseSQLModel
from models.member import Member
from models.booking import Booking
from models.inventory_item import InventoryItem
from sqlmodel import Session, SQLModel, create_engine


def load_from_csv(
    file_path: str, model: BaseSQLModel, session: Session
) -> list[BaseSQLModel]:
    with open(file_path, newline="", encoding="utf-8-sig") as csvfile:
        reader = csv.DictReader(csvfile)
        data = [model.from_csv_row(row) for row in reader]
        for item in data:
            session.add(item)
        session.commit()
    return data


MODEL_MAP = {
    "Booking": Booking,
    "InventoryItem": InventoryItem,
    "Member": Member,
}


def load_csv_by_model_name(
    file_path: str, model_name: str, session: Session
) -> list[BaseSQLModel]:
    if model_name not in MODEL_MAP:
        raise ValueError(
            f"Unknown model '{model_name}'. Choose from: {list(MODEL_MAP.keys())}"
        )
    model = MODEL_MAP[model_name]
    return load_from_csv(file_path, model, session)


def create_db():
    sqlite_file_name = "database.db"
    sqlite_url = f"sqlite:///{sqlite_file_name}"
    engine = create_engine(sqlite_url, echo=True)
    SQLModel.metadata.create_all(engine)


def seed_from_cli():
    parser = argparse.ArgumentParser(description="Load a CSV file into the database.")
    parser.add_argument("file_path", help="Path to the CSV file")
    parser.add_argument(
        "model_name",
        choices=list(MODEL_MAP.keys()),
        help="Model to load data into",
    )
    parser.add_argument(
        "--db-url",
        default="sqlite:///database.db",
        help="SQLAlchemy database URL (default: sqlite:///database.db)",
    )
    args = parser.parse_args()

    engine = create_engine(args.db_url)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        records = load_csv_by_model_name(args.file_path, args.model_name, session)
    print(f"Loaded {len(records)} {args.model_name} records.")


if __name__ == "__main__":
    seed_from_cli()
