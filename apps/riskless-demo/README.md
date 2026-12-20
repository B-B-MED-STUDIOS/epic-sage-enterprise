# Merge note — riskless-demo in epic-sage-enterprise

This is the `riskless-demo` repo merged into the canonical
`epic-sage-enterprise` home, at `apps/riskless-demo/`. It is a static
Next.js 14 demo: 7 components, pre-baked JSON data (`data/demo.json`), no
backend, no live system. The README below calls it a "simulated-live demo"
— the data is seeded, not live, and nothing here reasons, governs, or
orchestrates for real.

Not ported: the source repo's `.github/workflows/npm-publish-github-packages.yml`,
which publishes the demo as an npm package to GitHub Packages on release.
It was intentionally left out of the merged tree (it would publish from the
wrong repo and the demo is not a package). If a publish workflow is wanted
for the merged repo, that is a new decision.

---

# Riskless — Sovereign Harm-Minimisation Infrastructure

> **Founder demo.** EPIC + S.A.G.E + EPIC.OS multi-agent orchestration loop.

---

## What This Is

A controlled, simulated-live demo that proves:

- Real intelligence reasoning (EPIC)
- Real governance enforcement (S.A.G.E)
- Multi-agent orchestration (EPIC.OS)
- Auditability & sovereignty
- Clear path to national-scale infrastructure

## The Core Loop

1. User shows early signs of harm
2. EPIC reasons about it
3. S.A.G.E applies governance
4. EPIC.OS orchestrates agents
5. Action is executed
6. Audit trail is written

## Stack

- **Frontend:** React + Tailwind CSS
- **Data:** Pre-baked JSON (zero backend, zero latency, zero failure surface)
- **Deployment:** Vercel (one-command)

## Run Locally

```bash
npm install
npm run dev
```

Open `http://localhost:3000`

## Deploy

```bash
npx vercel --prod
```

## Demo Script

| Step | Line |
|------|------|
| Open | "Let me show you the core loop — the part that proves the architecture works." |
| User | "This user is showing early signs of harm." |
| EPIC | "EPIC analyses the behaviour and generates a recommendation with confidence and rationale." |
| S.A.G.E | "S.A.G.E applies governance rules and determines the appropriate action." |
| EPIC.OS | "EPIC.OS coordinates the agents to execute the decision." |
| Audit | "Everything is logged, auditable, and sovereign." |
| Close | "This is one vertical. The same architecture applies to housing, infrastructure, logistics, crisis response." |

---

*BUILTBY M.E.D — Infrastructure for the next decade.*
