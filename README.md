# Ten Takehome

## Requirements

- [Python](https://www.python.org/downloads/) >= 3.13
- [uv](https://docs.astral.sh/uv/getting-started/installation/) >= 0.11
- [Node.js](https://nodejs.org/) >= 24
- [npm](https://www.npmjs.com/) >= 10 (bundled with Node.js)

---

## API

### Setup

```bash
cd api
uv sync
```

### Seeding the database

Run both commands from the `api/` directory:

```bash
uv run load-csv db/seed/members.csv Member
uv run load-csv db/seed/inventory.csv InventoryItem
```

### Previewing the DB

```bash
uvx datasette database.db
```

### Running the server

```bash
uv run main.py
```

### OpenAPI docs

Open `http://localhost:8000/docs` in your browser.

### Running tests

```bash
uv run pytest
```

---

## Client

### Setup

```bash
cd client
npm install
```

### Running the dev server

```bash
npm run dev
```

Open `http://localhost:5173` in your browser.

### Running tests

```bash
npm test
```

### Building for production

```bash
npm run build
```
