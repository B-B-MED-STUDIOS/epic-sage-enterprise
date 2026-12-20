"""S.A.G.E. API — governance status, evaluations, decision chain."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_operator_token
from app.core.audit import verify_chain
from app.core.exceptions import SageBlockedError
from app.models.records import DecisionRecord
from app.services.governance.sage import SAGERulesEngine

router = APIRouter(prefix="/sage", tags=["S.A.G.E."])


class PricingEvaluationRequest(BaseModel):
    """Caller-supplied listing price to evaluate (no price is set here)."""

    base_price: float = Field(gt=0)
    price: float = Field(gt=0)
    property_id: str


class BookingEvaluationRequest(BaseModel):
    """Booking to evaluate against capacity."""

    property_id: str
    guests: int = Field(ge=0)
    capacity: int = Field(ge=0)


class ActionEvaluationRequest(BaseModel):
    """Operational action to run through the Four Locks + Policy Gate."""

    action: str
    subsystem: str = "SAGE"
    crosses_privacy_boundary: bool = False
    violates_architecture: bool = False
    against_principal_interests: bool = False
    consent_missing: bool = False
    cross_cultural: bool = False
    optimisation_outside_constraints: bool = False


def _decision_dict(decision) -> dict:
    return {
        "decision": decision.decision.value,
        "decision_type": decision.decision_type.value,
        "jurisdiction": decision.jurisdiction,
        "subsystem": decision.subsystem,
        "action": decision.action,
        "outcome": decision.outcome,
        "deciding_lock": decision.deciding_lock,
        "reason": decision.reason,
        "escalation_target": decision.escalation_target,
        "metadata": decision.metadata,
    }


@router.get("/status")
def status() -> dict:
    """S.A.G.E. status and the subsystem registry."""
    engine = SAGERulesEngine()
    return {
        "service": "S.A.G.E.",
        "full_name": "Sovereign Autonomous Governance Engine",
        "status": "Prototype",
        "certification": "None",
        "locks_order": ["IAI", "INI", "IOI", "AIA"],
        "subsystems": engine.list_subsystems(),
    }


@router.post("/evaluate-pricing", dependencies=[Depends(require_operator_token)])
def evaluate_pricing(body: PricingEvaluationRequest, db: Session = Depends(get_db)) -> dict:
    """Evaluate a caller-supplied listing price; the decision is sealed."""
    engine = SAGERulesEngine()
    decision = engine.evaluate_pricing(body.base_price, body.price, body.property_id)
    record = engine.seal(db, decision)
    result = _decision_dict(decision)
    result["decision_record_id"] = record.id
    return result


@router.post("/evaluate-booking", dependencies=[Depends(require_operator_token)])
def evaluate_booking(body: BookingEvaluationRequest, db: Session = Depends(get_db)) -> dict:
    """Evaluate a booking against capacity; the decision is sealed."""
    engine = SAGERulesEngine()
    decision = engine.evaluate_booking(body.property_id, body.guests, body.capacity)
    record = engine.seal(db, decision)
    result = _decision_dict(decision)
    result["decision_record_id"] = record.id
    return result


@router.post("/evaluate-action", dependencies=[Depends(require_operator_token)])
def evaluate_action(body: ActionEvaluationRequest, db: Session = Depends(get_db)) -> dict:
    """Run an action through the Four Locks and the Policy Gate Agent."""
    engine = SAGERulesEngine()
    try:
        decision = engine.evaluate_action(
            body.action,
            body.subsystem,
            crosses_privacy_boundary=body.crosses_privacy_boundary,
            violates_architecture=body.violates_architecture,
            against_principal_interests=body.against_principal_interests,
            consent_missing=body.consent_missing,
            cross_cultural=body.cross_cultural,
            optimisation_outside_constraints=body.optimisation_outside_constraints,
        )
    except SageBlockedError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    record = engine.seal(db, decision)
    result = _decision_dict(decision)
    result["decision_record_id"] = record.id
    return result


@router.get("/decisions")
def list_decisions(limit: int = 50, db: Session = Depends(get_db)) -> dict:
    """Most recent sealed decisions, newest first."""
    records = (
        db.query(DecisionRecord).order_by(DecisionRecord.id.desc()).limit(limit).all()
    )
    return {
        "count": len(records),
        "decisions": [
            {
                "id": r.id,
                "seq": r.seq,
                "created_at": r.created_at.isoformat(),
                "decision_type": r.decision_type,
                "jurisdiction": r.jurisdiction,
                "subsystem": r.subsystem,
                "action": r.action,
                "outcome": r.outcome,
                "decision": r.decision,
                "deciding_lock": r.deciding_lock,
                "hash": r.hash,
            }
            for r in records
        ],
    }


@router.get("/decisions/verify")
def verify_decisions(db: Session = Depends(get_db)) -> dict:
    """Verify the decision chain. A failure means the chain is compromised."""
    return {"chain_valid": verify_chain(db, DecisionRecord, "decision")}
