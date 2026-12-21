"""UNI-FORCE API — affordable cyber defence for small business and councils.

Prototype. No pilot, no customer, no deployment, no certification.
Phishing / business email compromise is PROPOSED as the first threat to
prove; Matt decides which single threat is proven first.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_operator_token
from app.models.records import UniForceChecklistState, UniForceIncident, UniForceSignal
from app.services.uniforce.checklist import (
    get_item,
    list_items,
    score_checklist,
)
from app.services.uniforce.engine import UniForceEngine
from app.services.uniforce.threats import get_threat, list_threats

router = APIRouter(prefix="/uniforce", tags=["UNI-FORCE"])

STATUS_NOTE = (
    "Prototype — no pilot, no customer, no deployment, no certification. "
    "Phishing / business email compromise is PROPOSED as the first threat "
    "to prove; Matt decides which single threat is proven first."
)


class EvaluateSignalRequest(BaseModel):
    """A signal to evaluate: what was seen, in plain words and indicators."""

    signal_type: str
    description: str
    indicators: list[str] = Field(default_factory=list)
    site: str = "Pilot site"


class CreateIncidentRequest(BaseModel):
    """A new incident: a threat seen at a site."""

    threat_id: str
    site: str
    description: str


class ChecklistUpdateRequest(BaseModel):
    """Mark one posture checklist item done or not done at a site."""

    item_id: str
    done: bool


def _incident_dict(incident: UniForceIncident) -> dict:
    return {
        "id": incident.id,
        "threat_id": incident.threat_id,
        "site": incident.site,
        "description": incident.description,
        "status": incident.status,
        "created_at": incident.created_at.isoformat(),
    }


def _posture(site: str, db: Session) -> dict:
    """The site's posture: score from DB checklist state, items with done flags."""
    rows = db.query(UniForceChecklistState).filter_by(site=site).all()
    done_ids = {row.item_id for row in rows if row.done}
    score, completed, total = score_checklist(done_ids)
    return {
        "site": site,
        "score": score,
        "completed": completed,
        "total": total,
        "checklist": [
            {
                "id": item.id,
                "label": item.label,
                "done": item.id in done_ids,
                "weight": item.weight,
            }
            for item in list_items()
        ],
    }


@router.get("/status")
def status() -> dict:
    """UNI-FORCE status: prototype, threat count, first-threat note."""
    return {
        "service": "UNI-FORCE",
        "full_name": "UNI-FORCE — Affordable Cyber Defence for Small Business and Councils",
        "status": "Prototype",
        "certification": "None",
        "threats": len(list_threats()),
        "note": STATUS_NOTE,
    }


@router.get("/threats")
def list_threats_endpoint() -> dict:
    """The threat catalogue, summary form."""
    threats = list_threats()
    return {"count": len(threats), "threats": [t.to_summary_dict() for t in threats]}


@router.get("/threats/{threat_id}")
def get_threat_endpoint(threat_id: str) -> dict:
    """One threat in full, including its playbook. 404 for unknown ids."""
    threat = get_threat(threat_id)
    if threat is None:
        raise HTTPException(status_code=404, detail=f"Unknown threat: {threat_id}")
    return threat.to_dict()


@router.post("/evaluate-signal", dependencies=[Depends(require_operator_token)])
def evaluate_signal(body: EvaluateSignalRequest, db: Session = Depends(get_db)) -> dict:
    """Evaluate a signal against the catalogue; the response is governed by the Four Locks."""
    engine = UniForceEngine()
    result = engine.evaluate_signal(
        body.signal_type, body.description, body.indicators, site=body.site, db=db
    )
    signal = UniForceSignal(
        created_at=datetime.now(timezone.utc),
        signal_type=body.signal_type,
        description=body.description,
        indicators_json=json.dumps(body.indicators),
        site=body.site,
        threat_id=result.threat_id,
        risk_score=result.risk_score,
        risk_level=result.risk_level,
        decision_record_id=result.decision_record_id,
    )
    db.add(signal)
    db.commit()
    return {
        "threat_id": result.threat_id,
        "threat_name": result.threat_name,
        "risk_score": result.risk_score,
        "risk_level": result.risk_level,
        "explanation": result.explanation,
        "recommended_actions": result.recommended_actions,
        "decision": result.decision,
        "deciding_lock": result.deciding_lock,
        "decision_record_id": result.decision_record_id,
    }


@router.post("/incidents", dependencies=[Depends(require_operator_token)])
def create_incident(body: CreateIncidentRequest, db: Session = Depends(get_db)) -> dict:
    """Open an incident for a known threat. 400 for unknown threat ids."""
    if get_threat(body.threat_id) is None:
        raise HTTPException(status_code=400, detail=f"Unknown threat: {body.threat_id}")
    incident = UniForceIncident(
        created_at=datetime.now(timezone.utc),
        threat_id=body.threat_id,
        site=body.site,
        description=body.description,
        status="open",
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return _incident_dict(incident)


@router.get("/incidents")
def list_incidents(db: Session = Depends(get_db)) -> dict:
    """All incidents, newest first."""
    incidents = (
        db.query(UniForceIncident).order_by(UniForceIncident.id.desc()).all()
    )
    return {"count": len(incidents), "incidents": [_incident_dict(i) for i in incidents]}


@router.post("/incidents/{incident_id}/advance", dependencies=[Depends(require_operator_token)])
def advance_incident(incident_id: int, db: Session = Depends(get_db)) -> dict:
    """Advance an incident open -> contained -> resolved.

    Each transition runs through the Four Locks and is sealed. 404 for
    unknown ids; 400 if already resolved.
    """
    incident = db.query(UniForceIncident).filter_by(id=incident_id).first()
    if incident is None:
        raise HTTPException(status_code=404, detail=f"Unknown incident: {incident_id}")
    engine = UniForceEngine()
    try:
        new_status = engine.next_incident_status(incident.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    _, record = engine.govern_action(
        f"advance UNI-FORCE incident {incident.id} from {incident.status} to {new_status}",
        db,
    )
    incident.status = new_status
    db.commit()
    return {
        "id": incident.id,
        "status": incident.status,
        "decision_record_id": record.id if record is not None else None,
    }


@router.get("/posture/{site}")
def get_posture(site: str, db: Session = Depends(get_db)) -> dict:
    """A site's defence posture score and checklist state."""
    return _posture(site, db)


@router.post("/posture/{site}/checklist", dependencies=[Depends(require_operator_token)])
def update_checklist(
    site: str, body: ChecklistUpdateRequest, db: Session = Depends(get_db)
) -> dict:
    """Mark one checklist item done or not done; returns the updated posture."""
    if get_item(body.item_id) is None:
        raise HTTPException(status_code=400, detail=f"Unknown checklist item: {body.item_id}")
    row = (
        db.query(UniForceChecklistState)
        .filter_by(site=site, item_id=body.item_id)
        .first()
    )
    now = datetime.now(timezone.utc)
    if row is None:
        row = UniForceChecklistState(
            site=site, item_id=body.item_id, done=body.done, updated_at=now
        )
        db.add(row)
    else:
        row.done = body.done
        row.updated_at = now
    db.commit()
    return _posture(site, db)


@router.get("/playbooks")
def list_playbooks() -> dict:
    """Every threat's defence playbook."""
    return {
        "count": len(list_threats()),
        "playbooks": [
            {
                "threat_id": threat.id,
                "title": threat.playbook.title,
                "steps": [
                    {"step": step.step, "detail": step.detail}
                    for step in threat.playbook.steps
                ],
            }
            for threat in list_threats()
        ],
    }
