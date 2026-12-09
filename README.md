# Retail Sales Analytics

An end-to-end sales dashboard built with PostgreSQL, FastAPI, SQLAlchemy, and React/Vite.

## Run

```bash
docker compose up --build
```

Open `http://localhost:5173`. The API is at `http://localhost:8000/docs`.

Compose starts PostgreSQL, waits for its health check, applies the schema on first database initialization, and runs the seed job before starting the API. The web service waits for the API health check and proxies `/api` requests to it. The seed job imports all four CSVs from `backend/data`. The live simulator is included in the API image:

```bash
docker compose run --rm api python live_feed_simulator.py --interval 3
```

Demo credentials:

| Username | Password | Role | Region |
|---|---|---|---|
| admin | admin123 | admin | all |
| north_mgr | north123 | regional_manager | North |
| south_mgr | south123 | regional_manager | South |
| west_mgr | west123 | regional_manager | West |

The frontend currently starts with the admin token. To change it, use browser local storage:

```js
localStorage.setItem("sales_token", "north123")
```

Obtain a demo token from `POST /api/v1/auth/token?username=admin&password=admin123`.

## API examples

```bash
curl -H "Authorization: Bearer admin" \
  "http://localhost:8000/api/v1/sales/summary?report_date=2026-12-06&region=North"

curl -H "Authorization: Bearer admin" \
  "http://localhost:8000/api/v1/sales/transactions?page=1&page_size=25&sort_by=sale_date&sort_dir=desc&category=Electronics"
```

## Tests

```bash
cd backend
python -m pytest

cd ../frontend
npm install
npm test
npm run build
```

The dashboard UI is split into focused header, filter, KPI, chart, and transaction-table components under `frontend/src/components`. Backend period-boundary tests cover a 31st against a 30-day prior month, leap February, and crossing into the previous year.

## Live feed

With Docker running:

```bash
docker compose run --rm api python live_feed_simulator.py --interval 3
```

The API exposes an authenticated SSE endpoint at `/api/v1/sales/events`. The browser uses bearer authentication, reconnects with exponential backoff, and throttles refreshes by 750 ms. Regional-manager events are restricted by store region.

## SQL design

`sql/sales_summary.sql` compares the first day of the reporting month through the report date with the prior month’s first day through the same elapsed day count. A reporting date of day 31 is clamped to the prior month end, for example 30 September or 30 November. The query uses CTEs, both dimensions, category totals, and guarded change/share calculations.

## Scaling

Thousands of viewers should not share direct database result polling. Publish insert/change notifications through PostgreSQL `LISTEN/NOTIFY` or a broker such as Redis Streams/Kafka, fan them out through the SSE gateway, and cache summary and transaction results briefly with their filter keys invalidated on changes. CDC can publish fact-table changes to the broker. The dashboard batches update signals and re-fetches only the affected resources.

## Security and trade-offs

SQL uses bound parameters and an allow-list for transaction sort columns. Regional access is derived from the authenticated principal, not a client-only filter. The implementation favors a compact demo over refresh tokens and broker infrastructure.

## Design note

This project demonstrates an end-to-end analytics slice rather than a production platform. PostgreSQL stores the supplied fact and dimension data; FastAPI handles validation, authentication, regional authorization, and responses; React renders KPIs, a chart, and transactions. The summary is parameterized SQL because the month-boundary rules and aggregations are easier to inspect in SQL than in ORM expressions. SQLAlchemy supplies the async database sessions and table models. The comparison clamps the previous month to its last day when the reporting day does not exist. Categories with no prior-period sales remain visible, and percentage change is null when the denominator is zero.

Regional scope comes from the authenticated user and is applied by the backend to summary, transactions, and SSE. The selected browser region is not trusted as authorization. Values are bound parameters, and sort identifiers come from a fixed allow-list. Demo passwords and tokens are intentionally simple; production would require hashed passwords, short-lived revocable tokens, and secrets managed outside source control.

The SSE demo checks for new rows periodically. That is simple but creates database reads for each connected viewer. At larger scale I would publish inserts through PostgreSQL notifications or CDC to a broker such as Redis Streams or Kafka, then fan out through a stream service. Briefly cached summaries could be invalidated when sales arrive, and browser refreshes batched. I would also add connection limits, backpressure, indexes, and monitoring.

With more time, I would add Alembic migrations, PostgreSQL integration tests, virtualized rows, and hardened authentication. For user-configured reports, I would never execute arbitrary generated SQL: accept a constrained schema, allow-list fields/operators, bind all values, and map identifiers through trusted code. Derive a mandatory region predicate from the authenticated principal, preferably reinforce it with transaction-local PostgreSQL row-level security, and test cross-region REST and stream access.
