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

## Client Architecture

- **React + Vite + TypeScript** — Vite provides fast HMR in dev and optimised ESM output for production. `vite-env.d.ts` types `ImportMetaEnv` so `import.meta.env.VITE_API_URL` is statically typed rather than `any`.
- **React Router v6** with `BrowserRouter` — two routes (`/inventory`, `/booking`) with a root redirect. Each route is wrapped in a `RouteErrorBoundary` (class component, required by the React error boundary API) so an uncaught render error in one page doesn't kill the nav or the other page.
- **TanStack Query** (`QueryClientProvider` lives in `App`, not `main.tsx`) — queries for inventory and members are cached and shared across pages; navigating from booking back to inventory costs no extra fetch. `retry: false` is set in tests so errors surface immediately without the default three retries.
- `src/api/` contains one file per API operation (`useInventory`, `useMembers`, `useBook`) and a central `keys.ts` for all query key arrays. This means query key strings are never duplicated and cache invalidation (e.g. invalidating `queryKeys.inventory` after a booking) has a single place to update.
- `src/consts.ts` is the single import point for runtime config — currently just `API`. All api hooks import from here; nothing hardcodes a URL.
- `src/types.ts` owns all shared interfaces and the `ERROR_MESSAGES` map + `formatApiError` helper. The map covers every `BookingErrorCode` variant from the API, so an unknown code falls back to the raw code string rather than silently swallowing it.

## Client Accessibility

- The booking error region is always mounted (empty string when no error) with `role="alert"` + `aria-live="assertive"` + `aria-atomic="true"` — mounting a live region after the fact can be missed by screen readers, so it is present from first render and updated in place.
- The confirmation message uses `role="status"` + `aria-live="polite"` — non-urgent, doesn't interrupt the user.
- The form receives `aria-describedby="booking-error"` only when an error is present, associating the error region with the form in the accessibility tree.

## Client Design Considerations

- **No UI library** — plain HTML elements keep the bundle small and the markup readable. Styling is intentionally out of scope for a takehome.
- **Pagination is not yet surfaced in the UI** — both inventory and members endpoints return `{ items, next_cursor }` and the client reads only `items`. `next_cursor` is typed but ignored; a "load more" or infinite scroll mechanism would consume it.
- **`useInventory` is called independently in both pages** — TanStack Query deduplicates the in-flight request and serves the cached result on the booking page, so there is no double fetch in normal usage.
- **Error boundaries reset on navigation** — `RouteErrorBoundary` is scoped per route element, so navigating away and back to a broken route will re-mount the component and retry. This is intentional: a transient error (network blip) shouldn't require a full page reload.
- **`VITE_API_URL` is inlined at build time** by Vite — it is not a runtime secret and must not contain credentials. `.env` is gitignored; `.env.example` documents the required variable for new contributors.

## Extensibility

- New models follow the `BaseSQLModel` + `from_csv_row()` pattern and are automatically picked up by `load-csv` once added to `MODEL_MAP` in `seed.py`.
- The `BookingErrorCode` enum is the single source of truth for error codes — adding a new error is one line and immediately surfaced in the OpenAPI schema.
- `settings.py` uses `pydantic-settings` with env var overrides, so any setting (DB URL, CORS origins, port) can be changed per environment without code changes.
- CORS origins are driven by `settings.cors_origins`, making it straightforward to add production domains.
- The test suite uses an in-memory SQLite DB with `StaticPool` and FastAPI's dependency override system — new routes get full integration test coverage with no infrastructure needed.
