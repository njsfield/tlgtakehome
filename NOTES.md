# Design Notes

## Architecture

- **SQLModel** is used for models, combining SQLAlchemy ORM and Pydantic validation in a single class definition — models serve as both DB tables and API schemas without duplication.
- **FastAPI dependency injection** (`Depends(get_session)`) is used for DB sessions, ensuring connections are always properly closed via the generator's `with` block.
- Models live in `api/models/`, routes in `api/routes/` — clear separation between data and transport layers.
- `BaseSQLModel` provides a shared base with a UUID primary key, making it easy to add new entities consistently.

## Validation

- Pydantic validation is explicitly triggered via `model_validate()` in `from_csv_row()` — necessary because SQLModel `table=True` models bypass validators when constructed directly via `cls(...)`.
- Field constraints (`ge=0` on counts) are enforced at the model layer, not just at the route layer, so they apply to both API and CSV ingestion paths.

## API Design

- HTTP errors use a structured `{"code": "..."}` detail body with a `BookingErrorCode` enum, giving the frontend a stable contract to map errors to user-facing copy without parsing strings.
- Cursor-based pagination is used over offset pagination to avoid skipped/duplicated rows on inserts between pages. Cursors are plain UUIDs (inventory, members) or ISO datetimes (bookings).
- `PaginatedResponse[T]` is a generic Pydantic model in `responses.py`, making it trivial to add pagination to any new endpoint with a single type parameter.
- `get_max_bookings()` is isolated as an injectable dependency — swapping it for a DB or config lookup requires no changes to the route logic.
- A global `ValueError` / `UnicodeDecodeError` handler in `main.py` catches malformed cursors at the app boundary and returns a clean 400 rather than a 500.

## Extensibility

- New models follow the `BaseSQLModel` + `from_csv_row()` pattern and are automatically picked up by `load-csv` once added to `MODEL_MAP` in `seed.py`.
- The `BookingErrorCode` enum is the single source of truth for error codes — adding a new error is one line and immediately surfaced in the OpenAPI schema.
- `settings.py` uses `pydantic-settings` with env var overrides, so any setting (DB URL, CORS origins, port) can be changed per environment without code changes.
- CORS origins are driven by `settings.cors_origins`, making it straightforward to add production domains.
- The test suite uses an in-memory SQLite DB with `StaticPool` and FastAPI's dependency override system — new routes get full integration test coverage with no infrastructure needed.
