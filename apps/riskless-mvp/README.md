# Riskless MVP

> **Merge note (epic-sage-enterprise consolidation, 20 Dec 2026):** this app was ported verbatim from the `riskless-mvp` repo into `apps/riskless-mvp/` of the merged tree. Two services were **removed from `docker-compose.yml`** because their build contexts do not exist in the source repo and the compose file could not start as written:
>
> - `analytics` — `build: ./analytics` referenced a directory that does not exist; there is no Python analytics consumer in the repo. The API still publishes every bet event to the Redis Stream (`riskless:events`, see `api/src/analyticsPublisher.ts`), but nothing consumes that stream yet.
> - `web` — `build: ./web` referenced a directory that does not exist; there is no React demo client in the repo. The API and its `/ws` coach channel are complete; the demo UI at `http://localhost:3000` does not exist.
>
> Compose now starts **3 services** (`postgres`, `redis`, `api`), not 5 — the README's original "starts all 5 services" line below is stale and is corrected here, not deleted. Other stale claims in the original README, kept below for the record:
>
> - `bash seed/seed.sh` — there is no `seed/` directory in the repo. Seeding is done automatically at API boot: `api/src/db.ts` (`initDb`/`seedTestData`) applies `schema.sql` and inserts the test user (`test-user-1` / `test@riskless.dev`) plus a seed session with 6 escalation events, idempotently.
> - The CI badge at the top links to `.github/workflows/ci.yml` — no `.github/` directory or workflow exists in the source repo, so the badge does not resolve to a real workflow.
> - Status: **prototype (v0.1.0)** — API only, no web demo, no analytics consumer, no CI. No prices, customers, revenue, or certifications are claimed anywhere in this app.
>
> **Code fixes made during the merge (20 Dec 2026, verified 5× each):** the source as committed did not type-check or lint clean, so three minimal fixes were applied inside this app only — no behaviour change intended:
>
> 1. `api/src/analyticsPublisher.ts` — `BetEvent` optional props now read `number | undefined` / `string | undefined` / `Record<string, unknown> | undefined`. `tsconfig.json` sets `exactOptionalPropertyTypes: true`, so passing possibly-undefined request-body values to `publishEvent` failed `tsc` with TS2379 (0/5 builds passed before; 5/5 after).
> 2. `api/src/index.ts` — the 9 async Express route handlers are wrapped in a small `asyncHandler` helper (defined just above the routes). Express 4 expects void-returning handlers; the unwrapped async handlers failed ESLint with 9× `@typescript-eslint/no-misused-promises` (0/5 lint runs passed before; 5/5 after). As a side effect, a rejected handler promise is now forwarded to Express instead of surfacing as an unhandled rejection.
> 3. `api/package.json` — added `"postbuild": "cp src/schema.sql dist/schema.sql"`. `db.ts` reads `schema.sql` from `__dirname` at boot, but `tsc` does not copy it into `dist/`, so `node dist/index.js` crashed on boot with `ENOENT: dist/schema.sql` — including in the Docker image, whose runtime stage copies only `dist/`. Verified: `dist/schema.sql` is now present after every build.
>
> **Boot note:** the API does **not** degrade gracefully — `start()` awaits `initDb()` with no error handling, so if Postgres is unreachable at boot the process exits immediately (`AggregateError [ECONNREFUSED]` on `localhost:5432`, observed 20 Dec 2026 with no Postgres running; Docker is not installed in the merge environment, so a full `docker compose up` was not run). It needs Postgres (`DATABASE_URL`) and Redis (`REDIS_URL`) up, plus `JWT_SECRET` (defaults to the insecure literal `change_me` if unset — set a real secret). `npm install` / build / lint were verified on Node v24.22.1; CI is documented for Node 20 and the Dockerfile uses `node:18-alpine` — none of those three agree. The source had no `package-lock.json`, so the Dockerfile's `npm ci` would have failed; verification generated one (`api/package-lock.json`, kept in the staged tree), but the Docker image build itself is still unverified — Docker is not installed in the merge environment.
>
> ---

> Real-time responsible gambling platform — emergent lock, self-exclusion, and WebSocket coach channel.

[![CI](https://github.com/B-B-MED-STUDIOS/riskless-mvp/actions/workflows/ci.yml/badge.svg)](https://github.com/B-B-MED-STUDIOS/riskless-mvp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Architecture

```
Web Demo (React)  ──WebSocket──▶  API (TypeScript/Express)
                                       │
                              ┌────────┼────────┐
                           Postgres  Redis   Redis Streams
                                               │
                                    Analytics Consumer (Python)
                                               │
                                           Postgres (insights)
```

## Quick Start

```bash
git clone https://github.com/B-B-MED-STUDIOS/riskless-mvp.git
cd riskless-mvp
cp .env.example .env          # set JWT_SECRET
docker-compose up --build     # starts all 5 services
# wait ~10 seconds, then:
bash seed/seed.sh
```

Open **http://localhost:3000** — the demo UI connects automatically.

## Services

| Service | Port | Description |
|---|---|---|
| API | 4000 | TypeScript/Express REST + WebSocket |
| Web | 3000 | React demo client |
| Postgres | 5432 | Primary datastore |
| Redis | 6379 | Locks, streams, pub/sub |
| Analytics | — | Python Redis Streams consumer |

## Test User

```
User ID : test-user-1
Email   : test@riskless.dev
Password: testpassword123
```

## Key Endpoints

| Method | Path | Description |
|---|---|---|
| POST | /auth/login | JWT login |
| POST | /sessions | Create gambling session |
| POST | /sessions/:id/events | Ingest bet event |
| GET | /sessions/:id/insights | Fetch analytics insights |
| POST | /users/:id/lock | Manual lock |
| DELETE | /users/:id/lock | Unlock (admin/cooldown) |
| POST | /users/:id/self-exclude | Self-exclusion |
| WS | /ws | Real-time coach messages |

## Environment Variables

See `.env.example` for all variables.

## Docs

- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)

## License

[MIT](LICENSE) © 2026 B-B-MED-STUDIOS
