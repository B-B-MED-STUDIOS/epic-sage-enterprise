"""AGE API — Accommodation Governance Engine (housing / tenancy / civic)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.deps import require_operator_token
from app.services.governance.age import AgeEngine

router = APIRouter(prefix="/age", tags=["AGE"])


class TenancyRequest(BaseModel):
    """Tenancy occupancy to evaluate."""

    occupants: int = Field(ge=0)
    bedrooms: int = Field(ge=0)


class RentChangeRequest(BaseModel):
    """Caller-supplied rent change to evaluate (AGE sets no rent)."""

    current_rent: float = Field(gt=0)
    proposed_rent: float = Field(gt=0)


class EmergencyAccommodationRequest(BaseModel):
    """Emergency accommodation need to evaluate."""

    people: int = Field(ge=0)
    beds_available: int = Field(ge=0)


def _age_dict(decision) -> dict:
    return {
        "decision": decision.decision.value,
        "decision_type": decision.decision_type.value,
        "action": decision.action,
        "outcome": decision.outcome,
        "deciding_lock": decision.deciding_lock,
        "reason": decision.reason,
    }


@router.get("/status")
def status() -> dict:
    """AGE status."""
    return {
        "service": "AGE",
        "full_name": "Accommodation Governance Engine",
        "status": "Prototype",
        "certification": "None",
        "note": (
            "Housing, tenancy and civic governance — a separate domain from "
            "S.A.G.E. (AI governance). The retired 'Architectural' expansion "
            "is not used."
        ),
    }


@router.post("/evaluate-tenancy", dependencies=[Depends(require_operator_token)])
def evaluate_tenancy(body: TenancyRequest) -> dict:
    """Evaluate a tenancy against the occupancy bound."""
    return _age_dict(AgeEngine().evaluate_tenancy(body.occupants, body.bedrooms))


@router.post("/evaluate-rent-change", dependencies=[Depends(require_operator_token)])
def evaluate_rent_change(body: RentChangeRequest) -> dict:
    """Evaluate a caller-supplied rent change against the governance bound."""
    return _age_dict(
        AgeEngine().evaluate_rent_change(body.current_rent, body.proposed_rent)
    )


@router.post(
    "/evaluate-emergency-accommodation", dependencies=[Depends(require_operator_token)]
)
def evaluate_emergency_accommodation(body: EmergencyAccommodationRequest) -> dict:
    """Evaluate emergency accommodation need (over-capacity escalates, never denies)."""
    return _age_dict(
        AgeEngine().evaluate_emergency_accommodation(body.people, body.beds_available)
    )
