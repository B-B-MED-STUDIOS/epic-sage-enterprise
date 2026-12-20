# Sovereign Website — Frontend

The React frontend for the BUILT BY M.E.D Studios sovereign website, ported
into this repo as the repo-root `frontend/` so the CI `frontend-build` job can
build it. It is the public-facing site for UNI / the sovereign stack:
6 pages (Home, Founder, Platforms, Demos, Dossier, Pilot), shadcn-style UI
components, and interactive demo consoles (EPIC Console, Worldview, S.A.G.E.
Ledger, Sovereign Agent chat).

## Status

Prototype / demo. The demo consoles poll the backend and display **simulated
demo data** — the backend labels every demo response `data_source="simulated"`.
Nothing here is live operational telemetry. The Sovereign Agent chat routes to
frontier models only when a model key is configured on the backend.

## Run it

```bash
npm install
cp .env.example .env   # REACT_APP_BACKEND_URL defaults to http://localhost:8001
npm start              # serves on http://localhost:3000
```

The backend lives in `apps/sovereign-website/backend/` and runs on `:8001`
(see its README). The frontend talks to it only via `REACT_APP_BACKEND_URL`
— config comes from the environment, never hard-coded.

## Build / test

```bash
npm run build   # craco build → build/
npm test        # craco test (jest); no test files are currently included
```

## npm, not Yarn

The original sovereign-website repo's README preferred Yarn, but Yarn is not
installed in this environment and the merged repo's CI uses npm
(`npm ci`, `npx tsc --noEmit`, `npm run build`). This tree therefore uses
npm, and `package-lock.json` is committed so CI's `npm ci` is deterministic.

## Stack

React 19, React Router 7, Tailwind CSS 3.4, CRACO 7, Axios.
