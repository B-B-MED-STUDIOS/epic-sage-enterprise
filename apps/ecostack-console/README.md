> **Mirror note — read-only copy.** This directory is a read-only mirror of the
> `bbmeds-ecostack-console` repo as merged into `epic-sage-enterprise`. The
> canonical live source is the `bbmeds-ecostack-console` repo, and the live
> deploy runs from there on Railway. Do not edit this copy expecting the live
> app to change — change the source repo instead.

# BBMEDS Ecostack — Command Console

Interactive base-model demo of the Built By M.E.D Studios (BBMEDS) sovereign ecostack, built for investor/technical demo purposes.

## What this is

A condensed, functional prototype covering the full BBMEDS stack (UNI-VURSE doctrine → EPIC.OS governance → SCROSS routing → S.A.G.E execution → CivicLens/Walk-To-Map → BOB → infrastructure planes → UNI device/OZ7 telecom), with two live simulators:

- **Governance simulator** — submit an event, watch it route through the documented governance command chain (SCROSS → EPIC.OS ruleset → execution → final authority), with a persisted decision log.
- **Telecom simulator** — compares OZ7 (sovereign protocol) against legacy SS7 routing with a hop-by-hop trace, security score, and latency comparison.

Governance outcomes and telecom traces are rule-based simulations of the documented architecture, not live production systems — see the in-app disclosure.

## Stack

Express + Vite + React + Tailwind CSS + shadcn/ui + Drizzle ORM (SQLite).

## Running locally

```bash
npm install
npm run dev
```

Serves on port 5000.

## Building

```bash
npm run build
```

## License

Proprietary — All Rights Reserved. See [LICENSE](./LICENSE). Third-party dependency attribution is in [THIRD-PARTY-LICENSES.md](./THIRD-PARTY-LICENSES.md) — all 349 scanned dependencies use permissive licenses (MIT, ISC, Apache-2.0, BSD, 0BSD, Unlicense); no copyleft dependencies were found.
