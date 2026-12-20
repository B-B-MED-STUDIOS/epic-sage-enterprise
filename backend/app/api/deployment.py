"""Deployment API — LGA planning records and the scale model."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_operator_token
from app.core.exceptions import GovernanceError
from app.services.deployment import model as deployment

router = APIRouter(prefix="/deployment", tags=["Deployment"])


class LgaRequest(BaseModel):
    """LGA to record as planned."""

    lga_name: str
    region: str = "Hunter"


@router.get("/lgas")
def list_lgas(db: Session = Depends(get_db)) -> dict:
    """All LGA deployment records (planned; zero deployed)."""
    records = deployment.list_deployments(db)
    return {
        "count": len(records),
        "lgas": [
            {
                "lga": r.lga_name,
                "region": r.region,
                "status": r.status,
                "spheres_planned": r.spheres_planned,
                "hand_units_planned": r.hand_units_planned,
                "spheres_deployed": r.spheres_deployed,
                "hand_units_deployed": r.hand_units_deployed,
            }
            for r in records
        ],
    }


@router.post("/lgas", dependencies=[Depends(require_operator_token)])
def plan_lga(body: LgaRequest, db: Session = Depends(get_db)) -> dict:
    """Record an LGA as planned (1 sphere + 10 hand units, zero deployed)."""
    record = deployment.plan_lga(db, body.lga_name, body.region)
    return {
        "lga": record.lga_name,
        "region": record.region,
        "status": record.status,
        "spheres_planned": record.spheres_planned,
        "hand_units_planned": record.hand_units_planned,
        "spheres_deployed": record.spheres_deployed,
        "hand_units_deployed": record.hand_units_deployed,
    }


@router.post("/lgas/{lga_name}/deploy", dependencies=[Depends(require_operator_token)])
def deploy_lga(lga_name: str, db: Session = Depends(get_db)) -> dict:
    """Attempt a deployment. Refused: no gated pilot clearance is recorded."""
    try:
        return deployment.deploy(db, lga_name)
    except GovernanceError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/scale")
def scale_model(lga_count: int = 538) -> dict:
    """Planning model: the locked per-LGA shape multiplied by a count.

    Not a forecast, not a commitment, no deployment claimed, no dollar
    figure. Default is the doctrine base case (538 LGAs).
    """
    try:
        return deployment.scale_model(lga_count)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
