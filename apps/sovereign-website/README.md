# Merge note — sovereign-website in epic-sage-enterprise

This is the `sovereign-website` repo merged into the canonical
`epic-sage-enterprise` home. The backend lives here
(`backend/server.py`); the frontend lives at the repo root in `frontend/`
because the CI `frontend-build` job expects `frontend/package.json`.
Run it as one app: backend on :8001, frontend on :3000.

Changes made in the merge (original repo text below is otherwise unchanged):

- `backend/server.py` no longer crashes at import when `MONGO_URL` is
  unset — it defaults to `mongodb://localhost:27017` with a warning, so the
  app can boot for a smoke test. DB-backed routes fail gracefully until
  MongoDB is reachable. All config is still env-only.
- CORS default changed from `*` to `http://localhost:3000,http://localhost:8001`
  (override with `CORS_ORIGINS`); `.env.example` updated to match.
- The demo endpoints (`/api/epic/metrics`, `/api/worldview/nodes`,
  `/api/sage/audit`) now return `"data_source": "simulated"`. Their values
  are seeded demo data, not live telemetry — the original README's "live"
  wording below refers to the interactive demos, not real systems.
- This repo has no LICENSE file of its own; the merged repo root `LICENSE`
  (MIT, Matt Dowley — BUILT BY M.E.D Studios) applies.
- Open naming decision (not changed in the merge): the site uses
  UNI-BALL / UNI-BOB names, while the locked deployment model in
  `backend/DESIGN.md` is 1 UNI-SPHERE + 10 hand units per LGA. See
  `docs/MERGE-PLAN.md`.

---

# BUILTBY M.E.D Studios — Sovereign Website
Multi-page sovereign systems studio website with live interactive demos
(EPIC Console, WORLDVIEW geospatial, S.A.G.E audit ledger, multi-LLM Sovereign Agent).

## Stack
- Frontend: React 19 + Tailwind CSS + CRACO + React Router
- Backend:  FastAPI (Python 3.11+) + Motor (MongoDB)
- LLM:      Emergent Universal Key (multi-provider: OpenAI, Anthropic, Gemini)

## Prerequisites
- Node.js 18+ and Yarn   (DO NOT use npm)
- Python 3.11+
- MongoDB 6+ running locally on mongodb://localhost:27017
  (macOS: `brew install mongodb-community && brew services start mongodb-community`)
  (Ubuntu: see https://www.mongodb.com/docs/manual/installation/)

## 1. Backend
```
cd backend
python3 -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then edit .env
# Put your Emergent Universal Key (sk-emergent-...) into EMERGENT_LLM_KEY
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```
Backend will be available at http://localhost:8001/api/

## 2. Frontend
```
cd frontend
yarn install
cp .env.example .env
yarn start
```
Frontend will be available at http://localhost:3000

## 3. Verify
Open http://localhost:3000 in your browser. Navigate to "Live Demos" — the
EPIC console, WORLDVIEW map, S.A.G.E audit ledger and Sovereign Agent chat
should all be live against your local backend.

## 4. Deploy to production
- Easiest:    Use Emergent's one-click Deploy from inside the workspace.
- Self-host:  Build with `yarn build` (frontend), serve the static files
              behind nginx/Caddy; run uvicorn behind gunicorn or systemd;
              point to a managed MongoDB (Atlas).

## File layout
backend/
  server.py            All /api/* endpoints
  requirements.txt
  .env                 (you create this from .env.example)

frontend/
  src/
    App.js             Router
    index.css          Theme + Tailwind config
    components/
      layout/          Navbar, Footer, Layout
      demos/           EpicConsole, Worldview, AuditLog, AgentChat
      ui-custom/       SectionHeader
      ui/              Shadcn primitives (Toaster etc.)
    pages/             Home, Founder, Platforms, Demos, Dossier, Pilot
    lib/               api.js (axios + MODELS), assets.js

## Customization quick-reference
- Colours / fonts:   frontend/tailwind.config.js + src/index.css (look for `bbm-` tokens)
- LLM models list:   frontend/src/lib/api.js  (MODELS array)
- Platform copy:     backend/server.py  -> /api/platforms route
- Pilot intake DB:   MongoDB collection `pilot_intake`
- Audit ledger:      backend/server.py  -> _build_audit_seed()
- Map nodes:         backend/server.py  -> /api/worldview/nodes
