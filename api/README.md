# API

## Setup

```bash
cd api
uv sync
```

## Seeding the database

Run both commands from the `api/` directory:

```bash
uv run load-csv db/seed/members.csv Member
uv run load-csv db/seed/inventory.csv InventoryItem
```

By default data is written to `database.db` in the current directory. To use a different database:

```bash
uv run db/seed/members.csv Member --db-url sqlite:///path/to/other.db
```

## Previewing the DB

```bash
uvx datasette database.db
```

## Running the server

```bash
uvicorn main:app --reload
```
