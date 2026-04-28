# Mock CRM API

A mock REST API that simulates a third-party CRM platform with realistic imperfections (rate limits, occasional 5xx,
cursor pagination, soft delete). Pair it with your sync engine for the Backend Engineer take-home test.

## Run

Add this snippet to your `docker-compose.yml`:

```yaml
services:
  mock-api:
    build: https://github.com/rubi-ai-eng/crm-api-mock.git#main
    environment:
      MOCK_API_KEY: demo-key-123
      ADMIN_TOKEN: admin-token-456
      RATE_LIMIT_PROBABILITY: "0.05"
      ERROR_5XX_PROBABILITY: "0.02"
    ports:
      - "8001:8000"
    volumes:
      - mock-data:/data

volumes:
  mock-data:
```

Then `docker compose up`. Docker clones this repo and builds the image — ~1min on first run, cached afterwards. The mock is reachable at `http://localhost:8001` from your host, or at `http://mock-api:8000` from another service in the same compose stack.

## Endpoints

Swagger UI is at **`http://localhost:8001/docs`** — that's the canonical reference. Quick summary:

| Method | Path                                                    | Purpose                     |
|--------|---------------------------------------------------------|-----------------------------|
| GET    | `/v1/companies`                                         | List (cursor pagination)    |
| GET    | `/v1/companies/{id}`                                    | Read                        |
| POST   | `/v1/companies`                                         | Create                      |
| PATCH  | `/v1/companies/{id}`                                    | Partial update              |
| DELETE | `/v1/companies/{id}`                                    | Soft delete                 |
| ...    | (same for `/v1/addresses`, `/v1/contacts`, `/v1/deals`) |                             |
| POST   | `/v1/deals/{id}/contacts/{contact_id}`                  | Associate                   |
| DELETE | `/v1/deals/{id}/contacts/{contact_id}`                  | Disassociate                |
| GET    | `/admin/health`                                         | Health                      |
| POST   | `/admin/reset`                                          | Wipe + reseed (admin token) |

### List query params

| Param             | Description                                               |
|-------------------|-----------------------------------------------------------|
| `limit`           | 1–200, default 50                                         |
| `cursor`          | Opaque, returned as `next_cursor` from previous page      |
| `updated_since`   | ISO 8601; returns rows with `updated_at >= updated_since` |
| `include_deleted` | `true` to include soft-deleted rows                       |

### Response shape (lists)

```json
{
  "data": [
    ...
  ],
  "next_cursor": "...",
  "has_more": true
}
```

### Error shape

```json
{
  "error": {
    "code": "rate_limited",
    "message": "..."
  }
}
```

## Auth

All `/v1/*` routes require:

```
Authorization: Bearer <MOCK_API_KEY>
```

Admin routes (`/admin/reset`) require `Authorization: Bearer <ADMIN_TOKEN>`.

## Imperfections

The mock injects failures by default:

| Var                      | Default | Effect                                          |
|--------------------------|---------|-------------------------------------------------|
| `RATE_LIMIT_PROBABILITY` | `0.05`  | 5% of requests return 429 + `Retry-After: 1-5s` |
| `ERROR_5XX_PROBABILITY`  | `0.02`  | 2% of requests return 502/503/504               |
| `RANDOM_SEED`            | `42`    | Reproducible failure pattern                    |

**For local debugging**, set both to `0` to disable chaos. The evaluation will run with the defaults above — make sure
your sync handles them.

## Sync semantics

- The `id` returned by the mock is the stable identifier — store it in your local DB as the record's `external_id`.
- `DELETE` is **soft**: it sets `deleted_at`, bumps `updated_at`, and the row vanishes from `GET` unless you pass `?include_deleted=true`. To detect deletes during incremental polling, query with `updated_since=<last_sync>&include_deleted=true` — creates, updates, and tombstones all surface in one call.
- Associating or disassociating a contact to a deal (`POST/DELETE /v1/deals/{id}/contacts/{contact_id}`) bumps the deal's `updated_at`, so N:N changes are detectable through the deal alone. `GET /v1/deals/{id}` embeds `contact_ids: string[]`.

## Field constraints (the rest is in `/docs`)

- `Deal.stage` ∈ `prospect | qualified | proposal | negotiation | won | lost` — anything else is a 422.
- `Address.country` is ISO 3166-1 alpha-2 (2 letters, e.g. `US`, `BR`).
- `Contact.email` is validated as an email — malformed input returns 422.
- `Deal.amount` is a non-negative decimal string; `currency` is a 3-letter ISO 4217 code.

## Reset

Reseed the DB to a known state:

```bash
curl -X POST http://localhost:8001/admin/reset \
  -H "Authorization: Bearer admin-token-456"
```

## Seed data

The mock comes pre-populated with **13 companies, 13 addresses, 16 contacts, and 6 deals**. Some companies are intentionally close in name to exercise your matching logic. IDs are deterministic across resets, so you can rely on them in fixtures.
