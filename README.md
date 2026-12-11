# Wiremit Transfers Service

A first-version USD transfers API built for the Wiremit Graduate Trainee Engineering practical. The implementation prioritises backend correctness, relational data integrity, automated tests, and repeatable container deployment.

## Engineering focus

**Primary focus: backend engineering and DevOps.** The core risk in a money-transfer workflow is correctness: validating ownership and limits, calculating fees without floating-point errors, persisting consistent amounts, and enforcing legal state transitions. The project therefore uses FastAPI, SQLAlchemy, PostgreSQL, Decimal arithmetic, pytest, Docker Compose, and GitHub Actions. The REST API is documented automatically by OpenAPI.

## Requirements implemented

- Three relational tables: `customers`, `recipients`, and `transfers`.
- Primary/foreign keys, uniqueness, indexes, monetary constraints, and a database-enforced status allow-list.
- Sample data: 3 customers, 4 recipients, and 10 transfers.
- Three requested operational SQL queries in `queries.sql`.
- Fee = max(3% of principal rounded to cents, USD 2.00).
- All five requested API routes, including ownership checks, amount validation, cancellation conflict handling, and status filtering.
- Automated unit and API tests, including invalid-input tests.
- Dockerfile, PostgreSQL + API Compose stack, environment-based database configuration, and GitHub Actions CI.

## Fee calculation

The practical specifies a 3% fee with a USD 2.00 minimum. Monetary values use `Decimal` and are rounded to two decimal places using `ROUND_HALF_UP`; binary floating-point is avoided. The minimum is applied after percentage rounding. For example, USD 66.67 produces USD 2.00 and USD 100.00 produces USD 3.00.

## Assumptions and design decisions

1. API JSON uses the brief's `customerId` and `recipientId` input names. Output fields use Python/SQL column names (`customer_id`, `recipient_id`) for consistency.
2. `amount` accepts at most two decimal places because the transfer currency is USD and the database stores cents.
3. Invalid amount values rejected by request validation return HTTP 422 (FastAPI's standard validation response); business-rule failures such as an unknown customer or a recipient belonging to another customer return HTTP 400.
4. `total` is the amount sent plus the fee paid by the customer. It is not a profit calculation.
5. The monthly SQL query includes transfers created during the current calendar month and reports principal and fees separately. It includes customers with at least one transfer in the month.
6. Sample records use synthetic names and reserved `.test` email addresses. They are not real customer data.
7. The practical does not define authentication, payment settlement, idempotency, FX, or recipient payout mechanics. Those are outside this first-version scope and must be added before production use.

## Run locally with Docker

Prerequisites: Docker Desktop (or Docker Engine) with the Compose plugin.

```bash
cp .env.example .env
# Edit .env and set POSTGRES_PASSWORD to a strong local password.
docker compose up --build
```

The API is available at `http://localhost:8000`. Interactive API docs: `http://localhost:8000/docs`.

The database container runs `schema.sql` and `sample_data.sql` on its **first initialisation**. PostgreSQL only runs these init scripts when its data directory is empty. To reset the disposable practical database and reload sample data:

```bash
docker compose down -v
docker compose up --build
```

**Warning:** `docker compose down -v` deletes the local PostgreSQL volume and all data stored in it. Do not use it against a database containing valuable data.

## Run tests

Python 3.12 is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
pytest -q
```

Tests use an isolated in-memory SQLite database and synthetic fixtures. They do not require a running PostgreSQL server. The deployment stack uses PostgreSQL.

## API quick reference

| Method | Path | Behaviour |
|---|---|---|
| GET | `/health` | Database connectivity check |
| POST | `/transfers` | Validate customer, recipient ownership and amount; calculate fee/total; create PENDING transfer |
| GET | `/transfers/{id}` | Retrieve one transfer |
| PATCH | `/transfers/{id}/cancel` | Cancel PENDING transfer; 409 for any other state |
| GET | `/customers/{id}/transfers` | List newest first; optional `?status=PENDING` |

Example create request:

```json
{
  "customerId": 1,
  "recipientId": 1,
  "amount": "100.00"
}
```

Expected financial result: `amount = 100.00`, `fee = 3.00`, `total = 103.00`, `status = PENDING`.

## Demonstrating the three SQL queries

Connect to the database:

```bash
docker compose exec db psql -U wiremit -d wiremit
```

Then run the statements in `queries.sql`. They demonstrate (a) pending transfers older than one hour with both names, (b) monthly principal and fee totals per customer in descending principal order, and (c) customers who have never sent a transfer.

## Suggested 10-minute presentation

1. **0:00–1:00 — Architecture:** Explain the API, PostgreSQL schema, Docker Compose, and test setup.
2. **1:00–2:00 — Start-up:** Run `docker compose up --build`; open `/docs`; show `/health`.
3. **2:00–4:00 — Valid transfer:** POST USD 100.00 for customer 1 / recipient 1; point out fee USD 3.00, total USD 103.00, and PENDING status.
4. **4:00–5:00 — Invalid transfer:** Try USD 9.99, then try a recipient owned by customer 2 with customer 1. Explain the validation responses.
5. **5:00–6:00 — Cancellation:** Cancel the newly created transfer, then cancel it again to demonstrate HTTP 409.
6. **6:00–8:00 — SQL:** Run all three queries from `queries.sql`.
7. **8:00–9:00 — Tests and CI:** Run `pytest -q` and show the GitHub Actions workflow.
8. **9:00–10:00 — Reflection:** Explain the use of Decimal/NUMERIC and database constraints. State what you would improve next.

## What I would improve next

- Add authentication/authorisation and customer-level access control.
- Add idempotency keys to prevent duplicate transfer creation on client retries.
- Model payment processing as an auditable state machine with immutable ledger entries and transactional outbox/event handling.
- Add structured logging, metrics, tracing, rate limiting, and security headers.
- Add PostgreSQL integration tests and migration management (Alembic).
- Add pagination to customer transfer history and explicit API error schemas.
- Add concurrency-safe cancellation using a conditional database update and transaction-level tests.

## Repository submission

Create a **public** GitHub, GitLab, or Bitbucket repository, commit the work in logical stages, and email its URL to `hr@wiremit.com` with subject `GT Practical: [Your full name]` by **Friday, 11 December 2026 at 5:00 pm Harare time**. Do not submit this ZIP as the final deliverable; the brief requires a public repository link. Do not push commits after the deadline.

Before submission, replace any personal placeholders in your repository metadata, inspect the complete code, run the tests and Docker demo yourself, and ensure you can explain every line and design decision.
