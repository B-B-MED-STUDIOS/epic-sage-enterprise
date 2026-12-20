# Merge plan — all 9 B-B-MED-STUDIOS repos into epic-sage-enterprise

**Date:** 20 December 2026
**Target:** public `epic-sage-enterprise` repo (branch `main`) — the ONE canonical home.
**Status:** merged tree built and verified locally at this directory. Nothing has
been pushed, committed, deleted, or archived in any GitHub repo. Source repos
stay intact. The live `bbmeds-ecostack-console` Railway deploy is untouched
and keeps running from its own repo.

**Governing spec:** UNI-Locked Consolidated Portfolio Doctrine, 20 December 2026
(51 pp). It outranks the prototype on any conflict. See `backend/DESIGN.md`
§7 for the 13 conflicts already resolved in the backend foundation.

**Standing rules applied:** everything verified 5× before being called done;
no shortcuts; judged on profit, performance, efficiency, reliability,
satisfaction, and privacy; no invented prices, customers, revenue,
certifications, or deployments; honest prototype / pre-seed status throughout.

## 1. Source inventory (cloned read-only 20 Dec 2026)

| # | Repo | Branch | Files | What it is |
|---|------|--------|-------|-----------|
| 1 | epic-sage-enterprise | main | 14 | Scaffold only (CI, Makefile, compose, LICENSE, README). Merge target. |
| 2 | UNI-VURSE | main | 19 | Working FastAPI prototype, 5 routers, in-memory, no tests. |
| 3 | sovereign-website | main | 79 | FastAPI backend (Motor/MongoDB) + React 19 + Tailwind frontend, 6 pages. |
| 4 | Walk-To-Map-Pilot | main | 3 | Empty — README, .gitignore, LICENSE only. |
| 5 | bbmeds-ecostack-console | master | 82 | Express + Vite + React + Tailwind + Drizzle/SQLite demo. LIVE on Railway from its own repo. |
| 6 | BOB-Identity-Bible | main | 4 | Static single-page app (index.html, app.js, styles.css). |
| 7 | med-sovereign-spec | main | 8 | Docs-only pipeline: 3 Markdown specs → .docx via Pandoc. |
| 8 | riskless-mvp | main | 17 | Express API, JWT auth, /ws coach channel, Dockerfile, compose. |
| 9 | riskless-demo | main | 18 | Static Next.js 14 demo, 7 components, seeded JSON, no backend. |

Total cloned: 244 files. Clone sources kept at
`~/workspace/your_files/epic-sage-merge-sources/` (not part of the push).

## 2. Target layout

```
epic-sage-enterprise (merged)
├── .github/                        # scaffold: ci.yml, release.yml, security.yml, templates, CODEOWNERS
│   └── workflows/spec-docs.yml     # NEW: med-sovereign-spec Pandoc build (paths: docs/spec-pipeline/**)
├── .gitignore  LICENSE  SECURITY.md  Makefile  README.md   # scaffold (README rewritten, see §6)
├── docker-compose.yml              # scaffold (backend+frontend+db+redis+prometheus+grafana)
├── backend/                        # EPIC // S.A.G.E backend foundation (from UNI-VURSE port)
│   ├── DESIGN.md  README.md  requirements.txt  seed.py  .env.example
│   └── app/  tests/                # 58 tests, 9 routers, Four Locks §6 order
├── frontend/                       # sovereign-website React frontend (CI frontend-build job)
│   ├── package.json  craco.config.js  tailwind.config.js  public/  src/
│   └── README.md  .env.example
├── apps/
│   ├── sovereign-website/backend/  # server.py + requirements.txt + .env.example
│   ├── ecostack-console/          # READ-ONLY mirror of bbmeds-ecostack-console
│   ├── bob-identity-bible/        # static SPA (python3 -m http.server 4173)
│   ├── riskless-mvp/              # api/ + fixed docker-compose.yml
│   ├── riskless-demo/             # Next.js 14 demo
│   └── walk-to-map-pilot/         # README + NOTE.md — specified, not implemented
├── docs/
│   ├── MERGE-PLAN.md               # this file
│   ├── uni-vurse-prototype/        # UNI-VURSE preserved as reference ONLY (superseded by backend/)
│   └── spec-pipeline/              # med-sovereign-spec (Makefile + docs/*.md)
└── infra/
    ├── docker/
    │   ├── Dockerfile.backend      # NEW
    │   └── Dockerfile.frontend     # NEW
    └── monitoring/prometheus/      # NEW: minimal prometheus.yml (compose references it)
```

## 3. Where each repo landed, and what stayed out

- **epic-sage-enterprise (scaffold):** kept whole at the root — `.github/`,
  `Makefile`, `docker-compose.yml`, `LICENSE`, `SECURITY.md`, `.gitignore`.
  `README.md` rewritten (was 189 bytes of scaffold text).
- **UNI-VURSE:** NOT built a second time. Its five services were already
  ported into `backend/` (the foundation build). The original prototype is
  preserved under `docs/uni-vurse-prototype/` as reference only, with a
  header stating it is superseded and `backend/` wins on any disagreement.
- **sovereign-website:** split by the CI contract. Frontend → `frontend/`
  (the CI `frontend-build` job expects `frontend/package.json`). Backend →
  `apps/sovereign-website/backend/`. See §4 for the three edits made to the
  backend in the merge.
- **Walk-To-Map-Pilot:** kept as-is (3 files) + `NOTE.md` stating it is
  specified, not implemented — no code, nothing to boot.
- **bbmeds-ecostack-console:** read-only mirror at `apps/ecostack-console/`,
  all 82 files including `package-lock.json` and `.nvmrc` (Node 20 pin).
  A "Mirror note" at the top of its README states the canonical live source
  is the `bbmeds-ecostack-console` repo and the live Railway deploy runs
  from there. Nothing in the source repo or Railway was touched.
- **BOB-Identity-Bible:** kept whole at `apps/bob-identity-bible/`.
- **med-sovereign-spec:** moved to `docs/spec-pipeline/` (Makefile, docs/,
  LICENSE, README, .gitignore). Its workflow was adapted to root
  `.github/workflows/spec-docs.yml` with paths limited to
  `docs/spec-pipeline/**`.
- **riskless-mvp:** kept whole at `apps/riskless-mvp/` except the compose
  fix in §4. A generated `api/package-lock.json` was added (none existed;
  the Dockerfile runs `npm ci`, which needs one).
- **riskless-demo:** kept whole at `apps/riskless-demo/` EXCEPT
  `.github/workflows/npm-publish-github-packages.yml`, which was NOT ported:
  it publishes the demo as an npm package to GitHub Packages on release,
  which would be wrong from the merged repo. Recorded here, not silently
  dropped.

**Stayed out everywhere:** `.venv/`, `node_modules/`, `__pycache__/`,
`*.pyc`, `.pytest_cache/`, `.ruff_cache/`, `*.db` (test.db), `dist/`,
`build/`, `.next/`, `output/` (generated docx), `.env` files (only
`.env.example` files are staged), `secrets/`, `*.pem`, `*.key`.
The root `.gitignore` covers all of these; generated dirs were removed from
the staged tree after verification.

**Licences:** every repo that had one is MIT; each LICENSE file was kept in
its app dir. `sovereign-website` has no LICENSE of its own — the merged
repo root LICENSE (MIT, Matt Dowley — BUILT BY M.E.D Studios) applies to it.

## 4. Conflicts and merge edits

| # | Conflict | Resolution |
|---|----------|-----------|
| 1 | UNI-VURSE vs epic-sage-enterprise duplicate the same five services | One canonical home: `backend/` (the ported + hardened foundation). Prototype kept as reference only under `docs/uni-vurse-prototype/`. |
| 2 | Two FastAPI backends (EPIC//S.A.G.E `backend/` vs sovereign-website `server.py`) | Kept separate: governance backend at `backend/`, website API at `apps/sovereign-website/backend/`. They serve different planes (governance vs website demos/intake) and do not share code. |
| 3 | CI `frontend-build` needs `frontend/package.json`; sovereign-website frontend is CRACO, not Vite | Ported the CRACO React frontend as `frontend/`. CI only requires `package.json` + `npm run build`, which CRACO satisfies. No Vite rewrite. |
| 4 | riskless-mvp compose references `./analytics` and `./web` build contexts that do not exist | Removed both services (documented in its README merge note). Compose now starts 3 services: postgres, redis, api. The API still publishes bet events to the Redis Stream `riskless:events`; nothing consumes it — that is a new work item, not a merge fix. |
| 5 | riskless-mvp `tsc` failed: `exactOptionalPropertyTypes: true` vs possibly-undefined body fields | Fixed `BetEvent` optional props to `number \| undefined` etc. in `api/src/analyticsPublisher.ts` (the compiler's own suggested fix). |
| 6 | riskless-mvp `eslint` failed: 9 async Express handlers return Promises where Express 4 expects void | Added a small `asyncHandler` wrapper in `api/src/index.ts` wrapping all 9 handlers; rejections now forward to Express. |
| 7 | riskless-mvp boot crashed: `db.ts` reads `schema.sql` from `__dirname` but `tsc` never copies it to `dist/` (Docker image would crash the same way) | Added `"postbuild": "cp src/schema.sql dist/schema.sql"` to `api/package.json`. |
| 8 | sovereign-website backend crashed at import when `MONGO_URL` unset (`os.environ["MONGO_URL"]`) | Defaults to `mongodb://localhost:27017` with a warning log; DB-backed routes fail gracefully until MongoDB is reachable. Config still env-only. |
| 9 | sovereign-website CORS default `*` (conflicts with IAI least-privilege, same as prototype conflict #4) | Default changed to `http://localhost:3000,http://localhost:8001`; `.env.example` updated to match. Override with `CORS_ORIGINS`. |
| 10 | sovereign-website demo endpoints return fabricated "live" metrics (uptime 1287 days, 8200 rps, audit height 824119, `verified: true`) | Responses now carry `"data_source": "simulated"` (`/api/epic/metrics`, `/api/worldview/nodes`, `/api/sage/audit`). Frontend EpicConsole header changed from "· LIVE" to "· SIMULATED". |
| 11 | riskless-demo README overclaims ("proves Real intelligence reasoning") for a seeded JSON demo | Merge note at the top of its README states plainly: seeded data, no backend, no live system. Original text kept below the note. |
| 12 | riskless-mvp README stale claims (5 services, `seed/seed.sh`, dead CI badge) | Corrected in its README merge note: 3 services; seeding is automatic in `db.ts` at boot; no CI workflow exists in the source. |
| 13 | Scaffold `docker-compose.yml` references `infra/docker/Dockerfile.backend`, `infra/docker/Dockerfile.frontend`, and `./infra/monitoring/prometheus`, none of which exist | Dockerfiles + minimal `prometheus.yml` added under `infra/` (see §5). Compose also references `backend/.env` (env_file) — Matt must create it from `backend/.env.example` before `docker compose up`; documented in the root README. |
| 14 | Scaffold compose sets a default Postgres password (dev-only) | Kept as-is (it is the scaffold's own dev default). Change it before any real use; noted in the root README. |
| 15 | Frontend `public/index.html` loads a third-party script (`assets.emergent.sh/scripts/emergent-main.js`) and renders a fixed "Made with Emergent" badge — an external service load, against the no-external-services / no-telemetry standard | Removed both the script tag and the badge anchor (2,395 bytes) from the merged copy. Post-edit build re-verified (see §6). Google Fonts links in the same file were LEFT (typography only) and are flagged in §7 for a self-hosting decision. |
| 16 | Frontend `npm install` fails on peer conflict (`date-fns@4.1.0` vs `react-day-picker@8.10.1` wanting v2/v3); first 5× build failed 5/5 on `ajv/dist/compile/codegen` missing (`--legacy-peer-deps` deduped top-level ajv to 6.15.0, but ajv-keywords needs ^8) | Installed with `--legacy-peer-deps`; added explicit devDependency `"ajv": "^8.20.0"` (top-level ajv now 8.20.0; 6.15.0 stays nested for v6 consumers). This mirrors what Yarn 1 resolved in the source repo. `package-lock.json` generated and staged so CI's `npm ci` is deterministic (`npm ci --dry-run` exits 0). |
| 17 | CI `frontend-build` runs `npx tsc --noEmit`, but this frontend is .jsx with no typescript package and no tsconfig — npx fetches an unrelated deprecated `tsc@2.0.4` package that prints "This is not the tsc command you are looking for" and exits 1 | LEFT as-is: CI runs it with `\|\| true`, so it cannot fail the job. The step is currently meaningless; adding real TypeScript + a tsconfig, or dropping the step, is a decision for Matt (see §7). `ci.yml` was not edited. |

## 5. New files written for the merge

- `README.md` (root) — rewritten: what the merged repo is, layout, how to run
  each piece, what secrets Matt must supply, honest prototype status.
- `docs/MERGE-PLAN.md` — this file.
- `infra/docker/Dockerfile.backend` — Python 3.12-slim, installs
  `backend/requirements.txt`, runs uvicorn on :8000. Env-driven config only.
- `infra/docker/Dockerfile.frontend` — Node 20 build stage (`npm ci` +
  `npm run build`), nginx stage serving the build on :80.
- `infra/monitoring/prometheus/prometheus.yml` — minimal scrape config so
  the scaffold compose volume mount resolves.
- `frontend/README.md` — run/build notes for the ported frontend.
- `apps/riskless-demo/README.md` — merge note prepended (original kept).
- `apps/riskless-mvp/README.md` — merge note prepended (original kept).
- `apps/sovereign-website/README.md` — merge note prepended (original kept).
- `apps/ecostack-console/README.md` — mirror note prepended (original kept).
- `apps/walk-to-map-pilot/NOTE.md` — stub notice.
- `docs/uni-vurse-prototype/README.md` — superseded header prepended.
- `.github/workflows/spec-docs.yml` — adapted from med-sovereign-spec's
  build-doc.yml (paths `docs/spec-pipeline/**`).
- `apps/riskless-mvp/api/package-lock.json` — generated by `npm install`
  (none existed; the Dockerfile's `npm ci` needs one).

## 6. Verification (5× where stated)

- **backend/** — pytest 58 passed ×5; ruff clean ×5; live boot on uvicorn:
  `/health`, `/`, `/docs`, `/sage/status`, `/worldview/api/summary` all 200;
  POST `/sage/evaluate-pricing` without token → 401, with token → 200 PERMIT
  (200 base, 250 requested = 1.25×). Run in the merged tree, not the build dir.
- **apps/sovereign-website/backend/** — boots 5/5 with minimal venv
  (fastapi/motor/pydantic/dotenv, pymongo==4.5.0 per requirements.txt);
  `/api/`, `/api/platforms` 200; `/api/epic/metrics`, `/api/worldview/nodes`,
  `/api/sage/audit` 200 with `"data_source": "simulated"`;
  GET `/api/pilot-intake` without Mongo → 500 in ~2s, server stays up;
  POST `/api/chat` without key → 500 `{"detail":"LLM key not configured"}`.
  Full requirements install (boto3, pandas, emergentintegrations, …) not run
  locally — only import-time deps were installed. Full function needs
  MongoDB 6 + `EMERGENT_LLM_KEY` (see §7).
- **apps/bob-identity-bible/** — `python3 -m http.server` serves `/`,
  `/app.js`, `/styles.css` all 200; title "BOB Practice Studio".
- **apps/riskless-mvp/api/** — `npm install` PASS; `npm run build` (tsc) 5/5
  PASS after fix #5 + #7; `npm run lint` (eslint) 5/5 PASS after fix #6.
  Boot NOT achieved: needs Postgres + Redis (none here, no Docker); with
  dummy env the process exits 1 on `ECONNREFUSED ::1:5432` before listen —
  it does not degrade gracefully. See §7.
- **apps/riskless-demo/** — `npm install` PASS (25 packages); `next build`
  5/5 PASS (static prerender, framework chunk 45.2 kB, main 32 kB); boot
  check: `next start` ready in 3.7s, GET / → 200, 4817 bytes. Local Node
  v24.22.1. `npm install` generated `package-lock.json` (52,925 bytes, none
  existed in the source); it IS staged for deterministic installs.
  `node_modules/` (254 MB) and `.next/` remain on disk, gitignored, and are
  NOT part of the staged push list.
- **frontend/** — `npm install` needs `--legacy-peer-deps` (peer conflict
  date-fns v4 vs react-day-picker v8, see §4 #16); succeeded in 4m40s,
  1,482 packages. `craco build` 5/5 PASS after the ajv fix (48s, 42s, 30s,
  16s, 16s; build/ 2.2 MB; 118.02 kB JS gzip, 11.25 kB CSS gzip; main bundle
  387,935 bytes). One further build PASS after the Emergent-script removal
  (§4 #15); built output has 0 Emergent refs. Serve check PASS: `python3 -m
  http.server` on `build/`, GET / → 200, 3,226 bytes, title "BUILTBY M.E.D
  Studios — Sovereign Systems Studio · Hunter Valley, NSW", `<div id="root">`
  present; JS + CSS assets 200. `npx tsc --noEmit` is meaningless here (see
  §4 #17). `npm test`: no tests exist (0 matches, 66 files checked); none
  added. Honesty labels changed: EpicConsole "· LIVE" → "· SIMULATED",
  Demos "LIVE CONSOLES" → "SIMULATED CONSOLES" + paragraph rewrite,
  Platforms "live capture" → "field capture". "Live Demos" nav labels left
  (they name the interactive section; the Demos page states the data is
  simulated). Verified on local Node v24.22.1 only — CI uses Node 20 (see
  §7). `node_modules/` (454 MB) and `build/` on disk, gitignored, NOT staged.
- **apps/ecostack-console/** — mirror verified byte-identical to source
  except the README mirror note (82 files; `package-lock.json` restored
  byte-identical after npm touched it). Node 24.22.1 `npm install` FAILED
  on better-sqlite3 11.10.0 (node-gyp header download, no prebuilt binary —
  same as the Railway Node 26 failure). Node 20.19.5 (official tarball in
  /tmp, nothing installed system-wide): `npm install` clean (441 packages);
  `npm run build` 5/5 PASS (23–32s each; dist/public + dist/index.cjs
  933.5 kB); `npm run check` (tsc) PASS; boot check: `NODE_ENV=production
  node dist/index.cjs` serves on its port, GET / → 200, 2,288 bytes, title
  "BBMEDS Ecostack — Command Console". Boot created `data.db*` in the mirror
  dir — deleted. `node_modules/` (401 MB) and `dist/` on disk, gitignored,
  NOT staged. Source repo and Railway untouched.
- **docs/spec-pipeline/** — Pandoc 3.1.3 installed via apt (this VM only;
  CI installs its own). `make all` 5/5 PASS with byte-identical outputs each
  run: Annex-A-Volume-1.docx 11,835 B, Annex-B-Volume-2.docx 12,305 B,
  MED-Operator-CLI-Sovereign-Spec.docx 13,962 B; all valid zips
  (`testzip()` + `[Content_Types].xml` present). Workflow adapted to
  `.github/workflows/spec-docs.yml` (paths `docs/spec-pipeline/**`,
  `working-directory: docs/spec-pipeline`, artifact path fixed to
  repo-root-relative `docs/spec-pipeline/output/*.docx`; YAML parses).
  `make clean` run after verification — no `output/` or `.docx` remains in
  the staged tree. First real test is the first CI run after push.
- **Dockerfiles / docker-compose.yml** — NOT run: Docker is not installed in
  this environment. Dockerfiles are written to the CI contract
  (`infra/docker/Dockerfile.backend`, `infra/docker/Dockerfile.frontend`)
  and compose syntax was checked by reading only. A Docker-equipped run is
  still needed (see §7).
- **CI workflows** — not executed here (no GitHub Actions runner locally).
  The `backend-test` job's assertions are replicated verbatim in
  `backend/tests/test_boot.py` (passing 5/5 above). The `frontend-build`
  job's steps are the ones verified for `frontend/` above once that result
  lands.

## 7. What still needs Matt (secrets, decisions, unmerged pieces)

1. **Secrets to supply at run/deploy time (env only, never committed):**
   `AUDIT_SIGNING_KEY` + `API_TOKEN` (backend); `MONGO_URL`, `DB_NAME`,
   `EMERGENT_LLM_KEY` (website backend); `JWT_SECRET` (riskless-mvp —
   defaults to the insecure literal `change_me` if unset; must be set for
   any real use); `DATABASE_URL`, `REDIS_URL` (riskless-mvp).
2. **Docker-equipped verification:** `docker compose up --build` (3-service
   riskless compose + root compose), the riskless `api` image build, and the
   two `infra/docker` image builds have never run — Docker is not installed
   here. CI's `docker-build` job covers the infra images on push.
3. **riskless-mvp cannot boot here:** needs Postgres 16 + Redis 7. No
   graceful degradation (dies before listen if Postgres is down). Redis
   outage behaviour unverified (Postgres fails first).
4. **riskless-mvp Node version disagreement:** local Node 24, CI Node 20
   (no workflow exists for it in the source), Dockerfile `node:18-alpine`.
   Pick one version for the app.
5. **No web demo and no analytics consumer exist for riskless-mvp** (source
   repo has neither). The API publishes to Redis Stream `riskless:events`;
   `GET /sessions/:id/insights` returns empty until a consumer writes to the
   `insights` table. Building either is new work, not a merge fix.
6. **No CI for riskless-mvp / riskless-demo / ecostack mirror in the merged
   tree.** The root CI covers `backend/` + `frontend/` + docker images only.
   Adding per-app CI is a new decision.
7. **Naming decision — UNI-BALL / UNI-BOB:** the website frontend and API
   use UNI-BALL (Autonomous Field Unit) and UNI-BOB (Embedded Cognitive
   Engine); the locked deployment model is 1 UNI-SPHERE + 10 hand units per
   LGA. Matt to decide whether UNI-BALL stays as the field-unit name or is
   retired. NOT renamed in this merge — flagged, not silently changed.
8. **Sovereign-website frontend README said Yarn, do not use npm** — but
   Yarn is not installed here and the merged CI uses npm. Verified with npm;
   Yarn parity not checked.
9. **Full sovereign-website backend requirements not installed locally**
   (boto3, pandas, numpy, emergentintegrations, …). Only import-time deps
   were verified. `pip install -r requirements.txt` in CI/Docker is the
   real check.
10. **Walk-To-Map-Pilot is unbuilt** (specified only). Needs an
    implementation decision, a pilot council + Operations Officer contact,
    and a map-tiles decision.
11. **Scaffold compose dev password** — change the default Postgres password
    before any real use (§4 #14).
12. **Root compose needs `backend/.env`** (env_file) created from
    `backend/.env.example` before `docker compose up`.
13. **CI `tsc` step is meaningless for this frontend** (§4 #17): decide
    whether to add real TypeScript + a tsconfig, or drop the `npx tsc
    --noEmit` step from `ci.yml`. Currently harmless (`|| true`).
14. **Google Fonts still load externally in `frontend/public/index.html`**
    (fonts.googleapis.com / fonts.gstatic.com). Self-hosting the fonts is a
    follow-up decision; the Emergent script was removed (§4 #15) but the
    fonts were left for typography.
15. **`frontend/package.json` still declares `"packageManager":
    "yarn@1.22.22"`** while this tree and CI use npm. Harmless (npm ignores
    it) but misleading — remove it or leave it.
16. **Latent date-fns risk in the frontend:** `calendar.jsx` uses
    `react-day-picker` v8, which peer-wants date-fns v2/v3, while v4.1.0 is
    installed. Build passes; the calendar's runtime behaviour under
    date-fns v4 is unverified — worth a UI smoke check.
17. **Frontend verified on Node 24 only.** Local Node is v24.22.1; CI uses
    Node 20 and no Node 20 was available here for the frontend. The ajv
    failure was module-resolution, not Node-version-specific, so it would
    have failed identically on Node 20 — but the passing build is proven on
    Node 24 only. (The ecostack mirror WAS verified on Node 20.19.5.)
18. **"Real-time" product-vision wording remains in the frontend**
    (Platforms "Real-time geospatial intelligence", CivicLens "real-time
    policy visibility", Dossier, Home). It describes intended capabilities,
    not displayed data; rewriting product copy is a Matt call.

## 8. Staged push list (files ready for the push)

**315 files, 2.9 MB**, in `~/workspace/your_files/epic-sage-merge/`.
Full manifest:
`~/workspace/your_files/epic-sage-merge-sources/STAGED-PUSH-LIST.md`.

| Area | Files | Notes |
|------|-------|-------|
| `backend/` | 62 | Foundation + DESIGN.md + tests (58 tests) |
| `frontend/` | 77 | Sovereign-website React frontend + generated package-lock.json |
| `apps/bob-identity-bible/` | 4 | Static SPA, serves 200 |
| `apps/ecostack-console/` | 82 | Read-only mirror (incl. package-lock.json, .nvmrc) |
| `apps/riskless-demo/` | 18 | Next.js demo + generated package-lock.json |
| `apps/riskless-mvp/` | 18 | API + fixed compose + generated package-lock.json |
| `apps/sovereign-website/` | 4 | backend/ (3 files) + README |
| `apps/walk-to-map-pilot/` | 4 | README + LICENSE + .gitignore + NOTE.md |
| `docs/` | 27 | MERGE-PLAN.md + uni-vurse-prototype (19) + spec-pipeline (7) |
| `.github/` | 9 | ci.yml, release.yml, security.yml, templates, CODEOWNERS, spec-docs.yml |
| `infra/` | 4 | 2 Dockerfiles + nginx.conf + prometheus.yml |
| Root files | 7 | README.md, Makefile, docker-compose.yml, LICENSE, SECURITY.md, .gitignore |

Excluded everywhere: `node_modules/` (riskless-mvp 108 MB, riskless-demo
254 MB, frontend 454 MB, ecostack 401 MB), `dist/`, `build/`, `.next/`,
`__pycache__/`, `*.pyc`, `*.db`, `.env` files, generated `output/`,
`.pytest_cache/`, `.ruff_cache/`. Those dirs exist on disk under the merged
tree for verification only and are gitignored.
