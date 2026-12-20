"""BOB API — continuity records, stub replies, Will Protocol."""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_operator_token
from app.services.bob.continuity import MODES, RECORD_TYPES, BobContinuity, will_protocol_spec

router = APIRouter(prefix="/bob", tags=["BOB"])


class ReplyRequest(BaseModel):
    """Prompt for BOB. The reply is a stub (prototype v0.2.0)."""

    prompt: str
    mode: str = "Default"


class RecordRequest(BaseModel):
    """Continuity record to add."""

    record_type: str
    content: dict
    mode: str = "Default"


@router.get("/status")
def status() -> dict:
    """BOB status: prototype v0.2.0, stub replies only."""
    return {
        "service": "BOB",
        "full_name": "BOB — Continuity of Memory, Identity, and Conscience Across Time",
        "status": "Prototype v0.2.0",
        "certification": "None",
        "voice": "Australian Morgan Freeman crossed with Steve the Crocodile Hunter (persona wording only — no voice is synthesised here)",
        "modes": MODES,
        "note": "Stub replies only — no live model, no inference.",
    }


@router.get("/modes")
def modes() -> dict:
    """The seven BOB personality modes."""
    return {"modes": MODES}


@router.post("/reply", dependencies=[Depends(require_operator_token)])
def reply(body: ReplyRequest, db: Session = Depends(get_db)) -> dict:
    """Ask BOB something. Returns a labelled stub reply."""
    bob = BobContinuity(db)
    try:
        return bob.reply(body.prompt, mode=body.mode)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/records")
def list_records(limit: int = 50, db: Session = Depends(get_db)) -> dict:
    """Continuity records for the custodian, newest first."""
    bob = BobContinuity(db)
    records = bob.list_records(limit=limit)
    return {
        "count": len(records),
        "custodian": bob.custodian,
        "records": [
            {
                "id": r.id,
                "created_at": r.created_at.isoformat(),
                "record_type": r.record_type,
                "mode": r.mode,
                "sealed": r.sealed,
                "content": json.loads(r.content_json),
            }
            for r in records
        ],
    }


@router.post("/records", dependencies=[Depends(require_operator_token)])
def add_record(body: RecordRequest, db: Session = Depends(get_db)) -> dict:
    """Add a continuity record."""
    if body.record_type not in RECORD_TYPES:
        raise HTTPException(status_code=400, detail=f"Unknown record type: {body.record_type}")
    bob = BobContinuity(db)
    try:
        record = bob.add_record(body.record_type, body.content, mode=body.mode)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"id": record.id, "record_type": record.record_type, "sealed": record.sealed}


@router.post("/records/{record_id}/seal", dependencies=[Depends(require_operator_token)])
def seal_record(record_id: int, db: Session = Depends(get_db)) -> dict:
    """Seal a record read-only."""
    bob = BobContinuity(db)
    try:
        record = bob.seal_record(record_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"id": record.id, "sealed": record.sealed}


@router.get("/will-protocol")
def will_protocol() -> dict:
    """The Will Protocol specification — specified only, never executed."""
    return will_protocol_spec()
