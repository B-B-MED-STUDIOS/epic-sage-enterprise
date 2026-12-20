"""EPIC.OS API — runtime status, mode gate, audit chain."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_operator_token
from app.core.exceptions import ProductionEscalationRefusedError
from app.services.epicos.runtime import EpicosRuntime, OperatingMode

router = APIRouter(prefix="/epicos", tags=["EPIC.OS"])


class ModeRequest(BaseModel):
    """Mode change request."""

    mode: str


class ModeWithClearanceRequest(BaseModel):
    """Gated mode change: a sealed S.A.G.E. PERMIT decision id is required."""

    mode: str
    clearance_decision_id: int


@router.get("/status")
def status(db: Session = Depends(get_db)) -> dict:
    """EPIC.OS runtime status, including audit-chain validity."""
    return EpicosRuntime(db).status()


@router.get("/audit")
def audit_trail(limit: int = 50, db: Session = Depends(get_db)) -> dict:
    """Most recent audit entries, newest first."""
    runtime = EpicosRuntime(db)
    entries = runtime.audit_trail(limit=limit)
    return {
        "count": len(entries),
        "entries": [
            {
                "id": e.id,
                "seq": e.seq,
                "created_at": e.created_at.isoformat(),
                "subsystem": e.subsystem,
                "event": e.event,
                "mode": e.mode,
                "hash": e.hash,
            }
            for e in entries
        ],
    }


@router.get("/audit/verify")
def verify_audit(db: Session = Depends(get_db)) -> dict:
    """Verify the EPIC.OS audit chain."""
    return {"chain_valid": EpicosRuntime(db).verify_audit_chain()}


@router.post("/mode", dependencies=[Depends(require_operator_token)])
def set_mode(body: ModeRequest, db: Session = Depends(get_db)) -> dict:
    """Request a mode change. Simulation only; gated modes are refused here."""
    runtime = EpicosRuntime(db)
    try:
        return runtime.set_mode(body.mode)
    except ProductionEscalationRefusedError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/mode-with-clearance", dependencies=[Depends(require_operator_token)])
def set_mode_with_clearance(body: ModeWithClearanceRequest, db: Session = Depends(get_db)) -> dict:
    """Switch to Controlled-Live or Production with a sealed PERMIT decision."""
    runtime = EpicosRuntime(db)
    try:
        return runtime.set_mode_with_clearance(body.mode, body.clearance_decision_id)
    except ProductionEscalationRefusedError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/modes")
def modes() -> dict:
    """Available operating modes."""
    return {"modes": list(OperatingMode.ALL), "default": OperatingMode.SIMULATION}
