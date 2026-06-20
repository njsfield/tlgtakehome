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

## Previewing the DB

```bash
uvx datasette database.db
```

## Running the server

```bash
uvicorn main:app --reload
```
