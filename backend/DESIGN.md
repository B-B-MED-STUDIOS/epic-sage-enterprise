# EPIC // S.A.G.E — Backend Foundation: Design Note

**Status:** Design freeze for the backend foundation build (Stage 3 — Demonstrate).
**Governing spec:** UNI-Locked Consolidated Portfolio Doctrine, 20 December 2026 (51 pp).
It outranks the UNI-VURSE prototype wherever they disagree. Conflicts are listed in §7.
**CI contract:** `.github/workflows/ci.yml` (epic-sage-enterprise, main) — the module paths
and assertions in §2 are hard requirements, not preferences.

## 1. What this build is

The single canonical home for the EPIC // S.A.G.E platform is the public
`epic-sage-enterprise` repo. This build ports the private UNI-VURSE working prototype
(FastAPI, five services: SAGE, EPIC, EPIC.OS, Flow Graph, WORLDVIEW) into
`epic-sage-enterprise`'s `backend/` and hardens it:

- in-memory stores → SQLite persistence (SQLAlchemy 2.0), matching CI's
  `DATABASE_URL` default (`sqlite:///./test.db`);
- hardcoded HMAC keys → environment-driven signing keys (blocker R1);
- open endpoints → operator bearer-token auth on all writes (blocker R2, prototype stage);
- no tests → pytest suite covering the CI assertions plus API smoke tests;
- loose policy → deterministic, inspectable rules evaluated under the Four Locks in
  Doctrine §6 order.

Maturity: **Prototype** (Doctrine §19: "working implementation exists").
The platform overall remains pre-seed / pre-revenue, with no customers, no external
certifications, no patents, no deployed system and no production service. Nothing here
claims otherwise.

## 2. CI contract (exact)

From `ci.yml`, `backend-test` job, `working-directory: backend`:

| CI expects | This build provides |
|---|---|
| `pip install -r requirements.txt` | `backend/requirements.txt`: fastapi, uvicorn, sqlalchemy, pydantic, networkx, httpx, pytest, ruff |
| `from app.core.config import cfg` | `app/core/config.py` — `cfg` settings object (env-driven, see §4) |
| `from app.services.governance.sage import SAGERulesEngine, Decision` | `app/services/governance/sage.py` |
| `from app.services.pricing.engine import compute_price, apply_waterfall` | `app/services/pricing/engine.py` |
| `w = apply_waterfall(1000.0)`; `abs(w.platform + w.operator + w.royalty - 1000.0) <= 0.02` | Waterfall shares sum exactly (integer-cent arithmetic, residual to operator) |
| `r = compute_price('test', 200.0, 10, date.today(), 0.75)`; `r.recommended_price > 0` | `compute_price(listing_id, base_price, nights, check_date, occupancy)` returns a `PricingResult` object with `.recommended_price` (per-night), `.per_night`, `.total`, deterministic |
| `sage.evaluate_pricing(200, 250, 'p1').decision == Decision.PERMIT` | Requested 1.25× base → PERMIT |
| `sage.evaluate_pricing(200, 300, 'p1').decision == Decision.ESCALATE` | Requested 1.50× base → ESCALATE |
| `sage.evaluate_booking('p1', 11, 10).decision == Decision.DENY` | 11 guests over capacity 10 → DENY |
| `pytest tests/ -v --tb=short` | `backend/tests/` |
| `ruff check app/` | Clean under ruff default rules |

Pricing rule derived from the CI cases (documented, not doctrine): PERMIT when
`requested ≤ 1.30 × base`; ESCALATE when `1.30 × base < requested ≤ 2.00 × base`;
DENY when `requested > 2.00 × base` or either price is non-positive. Booking rule:
DENY when `guests > capacity` or `guests ≤ 0`; otherwise PERMIT.

## 3. Doctrine locks enforced in code

- **Four Locks, §6 order (lower never overrides higher).** Every governed evaluation
  runs the lock chain in order and records the deciding lock:
  1. **IAI** — Architectural Integrity and the Privacy Boundary (unknown subsystem,
     undeclared interface, residency breach → refuse).
  2. **INI** — the Principal's Native Interests, Values, and Context (capacity, ceilings,
     principal harm → refuse/escalate).
  3. **IOI** — Intercultural Respect, Consent, Interpretive Humility (action needing
     consent not given → escalate).
  4. **AIA** — Optimisation and Invention Inside Hard Constraints (the optimisation
     decision itself — pricing band, allocation efficiency).
  BOB sits beneath the locks as continuity of memory, identity and conscience; it holds
  no authority to approve, alter policy, or execute governed actions.
- **S.A.G.E. naming (locked).** AI governance = Sovereign Autonomous Governance
  Engine. Housing / tenancy / civic = AGE, Accommodation Governance Engine
  (BOB-advised provisional). The two domains are separate modules and separate
  routers (`/sage`, `/age`); the governance engine never touches marketplace logic.
- **Deployment lock.** 1 UNI-SPHERE + 10 hand units per LGA; 538 LGAs base / 567
  upper. The deployment model validates this: any other per-LGA figure is rejected.
  Koala is a demo name only and appears nowhere as an architecture name.
- **No dollar figure (§20).** No BBMEDS/UNI price, fee, bundle or valuation exists in
  code or docs. The pricing engine evaluates caller-supplied listing prices only; it
  sets no platform price. See §7 for the reconciliation with CI.
- **Honesty (§19).** README and `/health` state Prototype / pre-seed / pre-revenue.
  No customer, certification, pilot, IRAP or deployment claim anywhere.
- **Sovereignty (§5).** Australian residency for persistent data; no external APIs in
  the data path; no telemetry; no offshore data. Dependencies are local libraries
  only. `DATA_RESIDENCY` is recorded as `Australia (ap-southeast-2, Sydney
  commercial region)` — per §25 item 4, ap-southeast-2 is **not** GovCloud.
- **No-Failure Rule (§5).** Under uncertainty, safe refusal. Unknown subsystem →
  BLOCKED. Audit-chain verification failure → governed actions refuse. Missing
  signing key in production → refuse to start.
- **Attestation, not logging (§7, ADR-001).** Every governed decision produces a
  sealed receipt: sequence number, timestamp, inputs, policy/rule applied, deciding
  lock, identity, HMAC-SHA256 hash chained to the previous hash. Keys are external
  (R1); HSM-backed keys remain an open blocker, recorded, not claimed.
- **Authority hierarchy (§6).** S.A.G.E. is the governance plane; EPIC.OS is the
  runtime substrate; peripherals (BOB, Flow, WORLDVIEW, OZ7 surfaces) operate
  under both. No peripheral may bypass S.A.G.E. for a governed action; no side
  channels. EPIC is advisory/presentational (§8): it cannot approve, enforce or
  grant access — allocation requires prior S.A.G.E. clearance.
- **Failure modes (§23).** Governance bypass, residency breach, mandatory external
  dependency, silent non-compliance and layer contamination are designed out
  (see §6).

## 4. Module layout

```
backend/
  requirements.txt  README.md  .env.example  seed.py
  app/
    __init__.py  main.py
    core/
      config.py      # cfg: DATABASE_URL, AUDIT_SIGNING_KEY, JWT_SECRET_KEY,
                     #   API_TOKEN, ENVIRONMENT, DATA_RESIDENCY, API_BASE_URL,
                     #   CORS_ORIGINS, waterfall shares (provisional defaults)
      security.py    # signing-key resolution (env -> ephemeral w/ warning),
                     #   HMAC helpers, bearer-token verification
      audit.py       # hash chain: append / verify; attestation receipt builder
      database.py    # SQLAlchemy engine/session/Base/init_db/get_db
    models/
      records.py     # DecisionRecord, AuditEntry, EpicEvent, Allocation,
                     #   LgaDeployment, BobContinuityRecord
    data/
      register.py    # 85-position register (§21) + annex hierarchy (§7) as
                     #   reference data (doctrine edition 20 Dec 2026)
      hunter_scenario.json   # ported seed scenario (synthetic data, labelled)
      deployment_seed.py     # Hunter LGAs, status "planned", 0 deployed
    services/
      governance/
        locks.py     # FourLocks enum (IAI, INI, IOI, AIA in order),
                     #   LockEvaluation, evaluate_locks()
        sage.py      # SAGERulesEngine, Decision (PERMIT/ESCALATE/DENY),
                     #   DecisionType, Policy Gate rules (backup ALLOW,
                     #   secret rotation REVIEW, network change ESCALATE,
                     #   data export ESCALATE), subsystem registry, policy store
        age.py       # AGE — accommodation governance (separate domain)
      pricing/
        engine.py    # compute_price, apply_waterfall, PricingResult
      epic/
        engine.py    # event fusion, predictive routing, allocation (DB-backed)
      epicos/
        runtime.py   # operating modes, audit chain, Production-escalation gate
      flow/
        graph.py     # 50-node Hunter graph (networkx), resettable state
      worldview/
        console.py   # operator console HTML + /api/summary (observational)
      bob/
        continuity.py # custodian, memory records, 7 modes, Will Protocol
                     #   (specified only — not operational)
      deployment/
        model.py     # LGA deployment lock validation (1 sphere + 10 units)
    api/
      deps.py        # require_operator (bearer token) for writes; get_db
      sage.py  epic.py  epicos.py  flow.py  worldview.py
      bob.py  deployment.py  register.py  age.py
  tests/
    conftest.py  test_boot.py  test_pricing.py  test_sage.py  test_locks.py
    test_audit_chain.py  test_api.py  test_flow.py  test_deployment.py
    test_register.py
```

## 5. Persistence

SQLAlchemy 2.0, SQLite by default (`DATABASE_URL`, default
`sqlite:///./test.db`). Tables: `decision_records`, `audit_entries`,
`epic_events`, `allocations`, `lga_deployments`, `bob_continuity_records`.
Every chain row carries `seq` (monotonic per chain), `prev_hash`, `hash`,
timezone-aware `created_at` (R4 — no naive datetimes anywhere). HMAC-SHA256
over canonical JSON (sorted keys, `hash` excluded), domain-separated
(`"SAGE"` / `"EPICOS"` prefixes) under the single configured signing key.
Verification recomputes the full chain; any mismatch → `verified = False` and
governed actions refuse.

The Flow Graph's node pressure/allocations are simulation state: kept in memory
(like the prototype), resettable via `reset_state()` for tests. Events and
allocations are persisted as records; the graph is the live simulation surface.

## 6. Secrets, auth, failure behaviour

- No secret is hardcoded. `AUDIT_SIGNING_KEY` from env; if absent and
  `ENVIRONMENT=production`, refuse to start; otherwise generate an ephemeral
  key per process with a loud startup warning (audit chains from that process
  are not verifiable after restart).
- Operator bearer token (`API_TOKEN`): required on all write endpoints
  (POST/PUT/DELETE). Reads are observational and open. This is prototype-stage
  operator auth — it addresses blocker R2's "no open endpoints" at this stage;
  full JWT user auth is a recorded follow-up, not claimed as done.
- `API_BASE_URL` from env (R3), default `http://127.0.0.1:8000`.
- CORS: explicit localhost origins only by default (`CORS_ORIGINS` env), not `*`.
- Timezone-aware datetimes everywhere (R4).
- Safe refusal: unknown subsystem/node/action, unverifiable chain, or missing
  clearance → explicit refusal with a reason, never silent proceed.

## 7. Doctrine / prototype / CI conflicts — resolved

| # | Conflict | Resolution (doctrine wins) |
|---|---|---|
| 1 | Prototype `sage/engine.py` calls S.A.G.E. "Sovereign-Scale Architectural Governance Engine" | Retired/invented expansion. Code uses locked **Sovereign Autonomous Governance Engine** (§2, §9). |
| 2 | Prototype hardcodes HMAC keys `b"SAGE_SECRET_KEY"` / `b"EPICOS_AUDIT_KEY"` | Blocker R1 (Critical). Keys are env-driven; no literal key in code. |
| 3 | Prototype EPIC.OS `data_residency: "ap-southeast-2"` unqualified | §25 item 4: ap-southeast-2 is AWS Sydney **commercial** region, not GovCloud. Recorded as such. |
| 4 | Prototype CORS `allow_origins=["*"]` | Conflicts with IAI privacy boundary / least privilege. Explicit localhost origins + env override. |
| 5 | Prototype in-memory decision log / audit chain | ADR-001 backend-authoritative truth: persisted hash-chained records in SQLite. |
| 6 | Prototype `record_decision(..., metadata: dict = {})` mutable default | Fixed: `metadata: dict \| None = None`. |
| 7 | Prototype `event.dict()` (pydantic v2 deprecated) | `model_dump()`. |
| 8 | Prototype has no auth, no tests | R2: bearer-token auth on writes; pytest suite (this build). |
| 9 | Doctrine §20 quarantines the "80/15/5" waterfall as unverified | CI asserts only that the three shares **sum** to the input. Shares are **configurable provisional modelling defaults** (platform 12 / operator 78 / royalty 10), labelled as such in config and docs. 80/15/5 appears nowhere. No split is doctrine. |
| 10 | Doctrine §20: no prices / no dollar figures | The pricing engine evaluates **caller-supplied** listing prices (accommodation/property context, AGE domain). It sets no BBMEDS/UNI price, fee or valuation. No price constant for any BBMEDS product exists in code. |
| 11 | Doctrine baseline Python 3.11 (§16) vs CI Python 3.12 | Code targets 3.11-compatible syntax; verified on local 3.12 (CI's version). Noted, not a conflict in practice. |
| 12 | Prototype WORLDVIEW / flow graph presented as live-ish console | Labelled demonstrator / simulation with synthetic data (§17 Stage 3, §19). |
| 13 | docker-compose expects Postgres/Redis/infra/docker | Out of scope for this build (backend foundation only). Those are "explored options, not confirmed deployed" (§16). SQLite default stands. |

## 8. Deliberately NOT built (yet)

- Frontend (React/TypeScript) — separate build; CI `frontend-build` stays
  scaffold-guarded until it exists.
- Full JWT user auth + user model (R2 follow-up; operator token now).
- HSM-backed key management (R1 follow-up; env keys now).
- Postgres/Redis, Docker images, monitoring (explored, not confirmed).
- IRAP assessment, PIA, pilot, any deployment claim.
- BOB voice synthesis / inference (BOB is prototype v0.2.0, stub only).
- Token hardware, Will Protocol execution, UNI hand-unit hardware.
- UNI-FORCE product code (roadmap only — no code in this build).
- Third Eye (disabled by policy in government mode; no enable action).

## 9. Verification plan

- `ruff check app/` and `pytest tests/ -v` run **5 independent times each**;
  all 5 must pass before the build is called done.
- Live boot test: `uvicorn app.main:app` + curl `/health`, `/`, `/docs`,
  `/sage/status`, `/worldview/api/summary`.
- CI boot assertions replicated verbatim in `tests/test_boot.py`.
