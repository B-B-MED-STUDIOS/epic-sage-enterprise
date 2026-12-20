# UNI-VURSE prototype — reference only (superseded)

> **Do not run this as a second implementation.** The prototype's five
> services (S.A.G.E., EPIC, EPIC.OS, Flow Graph, WORLDVIEW) have been
> ported, hardened, and superseded by the canonical backend in this repo at
> `backend/` (FastAPI, SQLite persistence, hash-chained audit, bearer-token
> auth on writes, 58 tests). See `backend/DESIGN.md` for the design note,
> including the 13 conflicts where the UNI-Locked Consolidated Portfolio
> Doctrine (20 December 2026) overruled the prototype.
>
> What is preserved below is the complete contents of the private
> `UNI-VURSE` repo, for provenance and reference. Its `prototype/Dockerfile`
> and `prototype/docker-compose.yml` are historical artefacts, not
> maintained. Known prototype shortcomings (fixed in `backend/`): hardcoded
> HMAC keys, open endpoints, no tests, in-memory decision log, S.A.G.E.
> called "Sovereign-Scale Architectural Governance Engine" (retired/invented
> expansion; the locked name is Sovereign Autonomous Governance Engine),
> CORS `allow_origins=["*"]`, pydantic v1 `.dict()` calls. If a file here and
> a file in `backend/` disagree, `backend/` wins.

---

# BUILT BY M.E.D Studios — Sovereign Systems Ecosystem

> Architecture. Intelligence. Assurance.
> EPIC is the intelligence tunnel. S.A.G.E is the law above it.

## Ecosystem Strata

| Stratum | Service | Responsibility |
|---------|---------|----------------|
| Governance | S.A.G.E | Policy, jurisdiction, decision types, audit |
| Intelligence | EPIC | Event fusion, routing, allocation engines |
| Runtime | EPIC.OS | Mode enforcement, audit chain, infra |
| Graph | Flow | 50-node pressure + routing graph |
| Engagement | WORLDVIEW | Operator console, governance console, API gateway |

## Quick Start

```bash
cd prototype
pip install -r requirements.txt
python main.py
# Open http://localhost:8000
```

## Structure

```
prototype/
  main.py            # Single-entry sovereign runtime
  sage/              # Governance engine
  epic/              # Intelligence engines
  epic_os/           # Runtime + audit chain
  flow/              # Flow graph (50 nodes)
  worldview/         # Operator console + API
  data/              # Seed scenario data
```

## Sovereign Doctrine

- All decisions tagged with type (Determination / Exception / Advisory)
- All decisions bound to a jurisdiction profile (e.g. NSW-Council)
- All subsystems carry a certification state (Draft / Operational / Legally-Bound / Deprecated)
- All state changes recorded in HMAC-SHA256 hash-chained audit ledger
- Data residency: AU regions only (ap-southeast-2)

---
*BUILT BY M.E.D Studios — ASIC registered April 2026 — Newcastle NSW Australia*
