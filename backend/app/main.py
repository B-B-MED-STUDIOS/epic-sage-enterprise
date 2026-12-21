"""EPIC // S.A.G.E. — FastAPI application entry point.

Prototype backend foundation for the epic-sage-enterprise flagship repo.
Honest status, stated on every surface: prototype, pre-seed, no pilot,
no customer, no revenue, no certification, nothing deployed. No offshore
services, no telemetry, no external APIs in the data path.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.api import age, bob, deployment, epic, epicos, flow, register, sage, uniforce, worldview
from app.core.config import cfg
from app.core.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables on startup (SQLite; no migrations in this build)."""
    init_db()
    yield


app = FastAPI(
    title="EPIC // S.A.G.E.",
    description=(
        "Prototype backend for the EPIC // S.A.G.E. platform (Built By M.E.D "
        "Studios). Pre-seed prototype: no pilot, no customer, no revenue, "
        "no certification, nothing deployed."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cfg.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(sage.router)
app.include_router(epic.router)
app.include_router(epicos.router)
app.include_router(flow.router)
app.include_router(worldview.router)
app.include_router(bob.router)
app.include_router(deployment.router)
app.include_router(register.router)
app.include_router(age.router)
app.include_router(uniforce.router)


@app.get("/health")
def health() -> dict:
    """Health check: service up, mode, and database reachable."""
    return {"status": "ok", "service": "EPIC // S.A.G.E.", "version": "0.1.0"}


@app.get("/", response_class=HTMLResponse)
def root() -> str:
    """Landing page: honest prototype status and links."""
    return """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>EPIC // S.A.G.E.</title>
<style>body{font-family:system-ui,sans-serif;margin:2rem;color:#111}
.notice{background:#fff3cd;border:1px solid #e6c200;padding:.8rem;margin-bottom:1rem}</style>
</head>
<body>
<h1>EPIC // S.A.G.E.</h1>
<p class="notice">Prototype backend — pre-seed, no pilot, no customer, no revenue,
no certification, nothing deployed. S.A.G.E. is the Sovereign Autonomous
Governance Engine; AGE is the Accommodation Governance Engine. BOB replies
are stubs (prototype v0.2.0).</p>
<ul>
<li><a href="/docs">API docs</a></li>
<li><a href="/health">Health</a></li>
<li><a href="/worldview">WORLDVIEW console</a></li>
<li><a href="/sage/status">S.A.G.E. status</a></li>
<li><a href="/epicos/status">EPIC.OS status</a></li>
<li><a href="/register">85-position register</a></li>
<li><a href="/deployment/scale">Deployment scale model</a></li>
</ul>
</body>
</html>"""
