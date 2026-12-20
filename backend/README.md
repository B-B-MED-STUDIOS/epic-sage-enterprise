# EPIC // S.A.G.E. backend

Prototype backend foundation for the **epic-sage-enterprise** flagship
repo (Built By M.E.D Studios). This is the ONE canonical home for the
EPIC // S.A.G.E. platform; the private UNI-VURSE prototype's five
services (S.A.G.E., EPIC, EPIC.OS, Flow Graph, WORLDVIEW) were ported and
hardened into `backend/` rather than built twice.

## Honest status

**Prototype. Pre-seed, pre-revenue. No pilot, no customer, no revenue,
no certification, nothing deployed.** BOB is prototype v0.2.0 with stub
replies only. The deployment model is 1 UNI-SPHERE + 10 hand units per
LGA, and every LGA in the seed data is "planned" with **zero deployed**.
No dollar figure appears anywhere in this codebase. The waterfall shares
(12 / 78 / 10) are configurable provisional modelling defaults, not
locked doctrine — the doctrine's quarantined "80/15/5" waterfall is not
used anywhere.

Governing spec: the UNI-Locked Consolidated Portfolio Doctrine
(20 December 2026). Where the prototype and the doctrine disagreed, the
doctrine won — see `DESIGN.md` in the build workspace for the conflict
table.

## Quick start

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in AUDIT_SIGNING_KEY and API_TOKEN
python seed.py         # Hunter LGAs (planned) + scenario data
uvicorn app.main:app --reload --port 8000
```

Then open <http://localhost:8000/docs> (API docs),
<http://localhost:8000/worldview> (console), or
<http://localhost:8000/health>.

## Layout

```
backend/
  app/
    core/        config, security (HMAC-SHA256), audit (hash chain), database, exceptions
    models/      SQLAlchemy records (decision chain, audit chain, events, allocations,
                 deployments, BOB continuity)
    data/        doctrine register (85 positions), annex hierarchy, Hunter scenario,
                 deployment seed
    services/
      governance/  locks (Four Locks, Doctrine §6 order), sage (S.A.G.E. rules engine),
                   age (Accommodation Governance Engine)
      pricing/     compute_price + apply_waterfall (CI contract)
      epic/        event fusion, predictive routing, governed allocation
      epicos/      operating modes + audit chain (Production gate)
      flow/        50-node Hunter graph
      worldview/   console + summary
      bob/         continuity records, stub replies, Will Protocol (specified only)
      deployment/  1 sphere + 10 units lock, scale model (not a forecast)
    api/         FastAPI routers (sage, epic, epicos, flow, worldview, bob,
                 deployment, register, age)
    main.py      app entry point
  tests/         pytest suite (CI assertions verbatim + API smoke tests)
  seed.py        seed script
  requirements.txt
```

## Rules the code enforces

- **Four Locks, in order** (IAI, INI, IOI, AIA): the first lock that
  refuses decides; the deciding lock is recorded with the decision.
- **S.A.G.E.** governs pricing (PERMIT ≤1.30× base, ESCALATE 1.30–2.00×,
  DENY >2.00× or non-positive), bookings (DENY when guests exceed
  capacity), and the Policy Gate Agent's locked rules (database backup →
  ALLOW; secret rotation → REVIEW; network change → ESCALATE to
  Infrastructure Director; data export → ESCALATE to Compliance Officer).
  Unknown actions escalate for human review (No-Failure Rule).
- **AGE** governs tenancy, rent changes and emergency accommodation.
  Over-capacity emergency accommodation escalates for human triage — it
  never refuses shelter.
- **EPIC** is advisory and presentational only: it cannot enforce,
  approve, or grant access. Allocations pass the Four Locks first and are
  sealed into the decision chain.
- **EPIC.OS** starts in Simulation. Controlled-Live and Production
  require a sealed S.A.G.E. PERMIT decision as clearance; a plain request
  is refused.
- **Audit and decision chains** are hash-chained (ADR-001 attestation:
  sequence numbers, previous/current hashes, HMAC-SHA256, sovereign
  fingerprint anchor). Keys come from the environment (blocker R1); an
  ephemeral key is generated only for local development, with a warning.
- **Writes require the operator bearer token** (blocker R2, prototype
  stage). Full per-user JWT auth is a recorded follow-up.
- **No offshore services, no telemetry, no external APIs** in the data
  path. SQLite by default (`DATABASE_URL`); Postgres/Redis/Docker are
  deliberately not wired in yet.

## Tests

```bash
pytest tests/ -q
ruff check app/
```

Both must pass. The build was verified 5× (five independent runs of each)
before being called done — see the build report.

## Deliberately NOT built yet

- Frontend (the repo's CI expects one; not part of this backend build)
- Full per-user JWT auth (operator bearer token only, prototype stage)
- HSM-backed key management (blocker R1 — env key only)
- Postgres / Redis / Docker wiring (SQLite default; docker-compose.yml in
  the repo is untouched)
- IRAP assessment, PIA, pilot, or any deployment claim
- BOB inference (stub replies only), token hardware, Will Protocol
  execution (specified only), UNI-FORCE code, Third Eye (disabled by
  policy in government mode — no enable action exists)
