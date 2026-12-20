"""EPIC API — event fusion, routing, governed allocation."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_operator_token
from app.core.exceptions import SageBlockedError, UnknownNodeError
from app.services.epic.engine import EpicEngine

router = APIRouter(prefix="/epic", tags=["EPIC"])


class EventRequest(BaseModel):
    """One event to ingest."""

    node_id: str
    event_type: str
    value: float
    source: str = "system"


class RouteRequest(BaseModel):
    """Route prediction request."""

    from_node: str
    to_node: str


class AllocationRequest(BaseModel):
    """Allocation request (governed by the Four Locks)."""

    from_node: str
    to_node: str
    resource_type: str
    quantity: float = Field(gt=0)
    priority: int = Field(default=1, ge=1, le=5)


@router.get("/status")
def status() -> dict:
    """EPIC status. Advisory and presentational only."""
    return {
        "service": "EPIC",
        "status": "Prototype",
        "certification": "None",
        "note": "Advisory and presentational only — cannot enforce, approve, or grant access.",
    }


@router.post("/events", dependencies=[Depends(require_operator_token)])
def ingest_event(body: EventRequest, db: Session = Depends(get_db)) -> dict:
    """Ingest one event and update node pressure."""
    engine = EpicEngine(db)
    try:
        event = engine.ingest_event(body.node_id, body.event_type, body.value, body.source)
    except UnknownNodeError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {
        "id": event.id,
        "node_id": event.node_id,
        "event_type": event.event_type,
        "value": event.value,
        "pressure_after": event.pressure_after,
        "created_at": event.created_at.isoformat(),
    }


@router.get("/events")
def list_events(limit: int = 50, db: Session = Depends(get_db)) -> dict:
    """Most recent events, newest first."""
    engine = EpicEngine(db)
    events = engine.list_events(limit=limit)
    return {
        "count": len(events),
        "events": [
            {
                "id": e.id,
                "node_id": e.node_id,
                "event_type": e.event_type,
                "value": e.value,
                "source": e.source,
                "pressure_after": e.pressure_after,
                "created_at": e.created_at.isoformat(),
            }
            for e in events
        ],
    }


@router.get("/pressure/{node_id}")
def get_pressure(node_id: str, db: Session = Depends(get_db)) -> dict:
    """Current pressure on one node."""
    engine = EpicEngine(db)
    try:
        return {"node_id": node_id, "pressure": engine.get_pressure(node_id)}
    except UnknownNodeError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/route")
def predict_route(body: RouteRequest, db: Session = Depends(get_db)) -> dict:
    """Predict the shortest route between two nodes."""
    engine = EpicEngine(db)
    try:
        return engine.predict_route(body.from_node, body.to_node)
    except UnknownNodeError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/allocations", dependencies=[Depends(require_operator_token)])
def create_allocation(body: AllocationRequest, db: Session = Depends(get_db)) -> dict:
    """Allocate resources between two nodes, governed by the Four Locks."""
    engine = EpicEngine(db)
    try:
        allocation = engine.allocate(
            body.from_node, body.to_node, body.resource_type, body.quantity, body.priority
        )
    except UnknownNodeError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except SageBlockedError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return {
        "id": allocation.id,
        "from_node": allocation.from_node,
        "to_node": allocation.to_node,
        "resource_type": allocation.resource_type,
        "quantity": allocation.quantity,
        "priority": allocation.priority,
        "sage_decision_id": allocation.sage_decision_id,
        "created_at": allocation.created_at.isoformat(),
    }


@router.get("/allocations")
def list_allocations(limit: int = 50, db: Session = Depends(get_db)) -> dict:
    """Most recent allocations, newest first."""
    engine = EpicEngine(db)
    allocations = engine.list_allocations(limit=limit)
    return {
        "count": len(allocations),
        "allocations": [
            {
                "id": a.id,
                "from_node": a.from_node,
                "to_node": a.to_node,
                "resource_type": a.resource_type,
                "quantity": a.quantity,
                "priority": a.priority,
                "created_at": a.created_at.isoformat(),
            }
            for a in allocations
        ],
    }
