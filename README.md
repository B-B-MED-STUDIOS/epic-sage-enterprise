# epic-sage-enterprise

**EPIC // S.A.G.E Sovereign Platform — Built By M.E.D Studios | v4.0.0**

The ONE canonical home for the EPIC // S.A.G.E platform, formed by merging
all 9 B-B-MED-STUDIOS repositories into this repo (20 December 2026).
See `docs/MERGE-PLAN.md` for the full merge plan, per-repo provenance,
conflicts resolved, and what still needs Matt.

**Honest status: prototype. Pre-seed, pre-revenue. No pilot, no customer, no
revenue, no certification, nothing deployed.** BOB is prototype v0.2.0 with
stub replies only. Every LGA in the seed data is "planned" with zero
deployed. No dollar figure appears anywhere in this codebase.

## What lives here

| Path | What it is | Run it |
|------|-----------|--------|
| `backend/` | EPIC // S.A.G.E governance backend — FastAPI, Four Locks in Doctrine §6 order, S.A.G.E. + AGE, pricing engine, hash-chained audit, SQLite | `cd backend && pip install -r requirements.txt && uvicorn app.main:app` (:8000) |
| `frontend/` | Sovereign-website React frontend — React 19 + Tailwind + CRACO, 6 pages | `cd frontend && npm install && npm start` (:3000) |
| `apps/sovereign-website/backend/` | Website API — FastAPI + Motor/MongoDB: pilot intake, demo endpoints, multi-LLM chat | `uvicorn server:app --port 8001` (needs MongoDB 6 + `EMERGENT_LLM_KEY`) |
| `apps/ecostack-console/` | READ-ONLY mirror of `bbmeds-ecostack-console` (live on Railway from its own repo — do not edit here expecting the live app to change) | See its README |
| `apps/bob-identity-bible/` | BOB static single-page app | `python3 -m http.server 4173` |
| `apps/riskless-mvp/` | Riskless API — TypeScript/Express, JWT auth, /ws coach channel | Needs Postgres 16 + Redis 7; see its README |
| `apps/riskless-demo/` | Riskless static Next.js 14 demo (seeded JSON, no backend) | `npm install && npm run dev` (:3000) |
| `apps/walk-to-map-pilot/` | Specified, not implemented — README + note only | — |
| `docs/spec-pipeline/` | Spec docs pipeline — 3 Markdown specs → .docx via Pandoc | `make -C docs/spec-pipeline all` |
| `docs/uni-vurse-prototype/` | Original UNI-VURSE prototype, reference only — superseded by `backend/` | — |

## Quick start (full stack via Docker)

```bash
cp backend/.env.example backend/.env   # then fill in AUDIT_SIGNING_KEY + API_TOKEN
docker compose up --build
```

Backend on :8000, frontend on :3000. Change the scaffold compose's default
Postgres password before any real use.

## Secrets (env only — never commit)

| Secret | Used by |
|--------|---------|
| `AUDIT_SIGNING_KEY` | `backend/` (refuses to start in production without it) |
| `API_TOKEN` | `backend/` operator bearer token for writes |
| `MONGO_URL`, `DB_NAME` | `apps/sovereign-website/backend/` |
| `EMERGENT_LLM_KEY` | `apps/sovereign-website/backend/` (`/api/chat`) |
| `JWT_SECRET` | `apps/riskless-mvp/api/` (defaults to insecure `change_me` — set it) |
| `DATABASE_URL`, `REDIS_URL` | `apps/riskless-mvp/api/` |

## Rules of this repo

- **Four Locks, §6 order:** IAI, INI, IOI, AIA — lower never overrides higher.
  S.A.G.E. = Sovereign Autonomous Governance Engine. AGE = Accommodation
  Governance Engine. The retired "Architectural" expansion appears nowhere.
- **Deployment lock:** 1 UNI-SPHERE + 10 hand units per LGA; 538 LGAs base,
  567 upper. Koala is a demo name only.
- **No dollar figure** anywhere in code or docs. Waterfall shares in
  `backend/` are configurable provisional modelling defaults, not doctrine.
- **No telemetry, no offshore data, no external APIs in the data path.**
  Demo endpoints are labelled `data_source: "simulated"`.
- **Verify 5×:** five independent passes before anything is called done.

## CI

`.github/workflows/ci.yml` — `backend-test` (boot assertions + pytest +
ruff), `frontend-build` (npm install + tsc + build), `docker-build`
(infra Dockerfiles). `spec-docs.yml` builds the spec .docx files on changes
under `docs/spec-pipeline/`.
