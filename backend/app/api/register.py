"""Register API — the doctrine's 85-position register and annex hierarchy.

Read-only reference data from the UNI-Locked Consolidated Portfolio
Doctrine (§21 register, §7 annex hierarchy). Nothing here is operational
state and nothing can be written through this API.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.data.register import ANNEXES, get_position, list_positions, positions_by_family

router = APIRouter(prefix="/register", tags=["Register"])


@router.get("")
def list_register() -> dict:
    """All 85 register positions, in order."""
    positions = list_positions()
    return {"count": len(positions), "positions": positions}


@router.get("/annexes")
def annexes() -> dict:
    """The MD-00 annex hierarchy (Doctrine §7)."""
    return {"count": len(ANNEXES), "annexes": ANNEXES}


@router.get("/family/{family}")
def by_family(family: str) -> dict:
    """Register positions in one family."""
    positions = positions_by_family(family)
    if not positions:
        raise HTTPException(status_code=404, detail=f"Unknown family: {family}")
    return {"family": family, "count": len(positions), "positions": positions}


@router.get("/{number}")
def one_position(number: int) -> dict:
    """One register position by number (1-85)."""
    position = get_position(number)
    if position is None:
        raise HTTPException(status_code=404, detail=f"No register position {number}")
    return position
