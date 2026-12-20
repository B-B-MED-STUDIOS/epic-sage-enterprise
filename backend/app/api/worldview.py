"""WORLDVIEW API — console HTML and JSON summary."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.services.worldview.console import build_summary, render_console

router = APIRouter(prefix="/worldview", tags=["WORLDVIEW"])


@router.get("", response_class=HTMLResponse)
def console(db: Session = Depends(get_db)) -> str:
    """The WORLDVIEW HTML console (auto-refresh every 10 seconds)."""
    return render_console(db)


@router.get("/api/summary")
def summary(db: Session = Depends(get_db)) -> dict:
    """WORLDVIEW summary as JSON."""
    return build_summary(db)
