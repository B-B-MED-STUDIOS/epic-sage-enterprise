"""BOB — continuity of memory, identity and conscience across time.

Doctrine §10. BOB is the running-thinking system and the voice companion.
This build implements the continuity layer only:

- Custodian: BOB holds the custodian's memory, identity and conscience
  across time. Records belonging to prior generations are sealed read-only.
- Seven personality modes: Default, Coach, Bestie, Man's Best Friend,
  Tutor, PT, Lifestyle.
- Replies are STUB replies (prototype v0.2.0): BOB has no live model in
  this build, so every reply is labelled as a stub. The wording follows
  the persona Matt set — an Australian Morgan Freeman crossed with Steve
  the Crocodile Hunter: deep, calm, warm authority with infectious
  enthusiasm and plain Aussie English — but no voice is synthesised here
  and no claim is made that a real voice exists.
- Will Protocol: specified only. It is never executed by this code; the
  method records the specification and refuses execution.
- No biometric content is ever stored: S.A.G.E. sees events and
  authorisation records only.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from app.core.exceptions import GovernanceError
from app.models.records import BobContinuityRecord

MODES: list[str] = [
    "Default",
    "Coach",
    "Bestie",
    "Man's Best Friend",
    "Tutor",
    "PT",
    "Lifestyle",
]

RECORD_TYPES = ("memory", "attestation", "handover")

# Stub reply templates per mode. Every reply is labelled as a stub.
_STUB_REPLIES: dict[str, str] = {
    "Default": "G'day — I'm BOB, and this is a stub reply. The real BOB is still a prototype, so I can record what you tell me and show you what's on file, but I can't think it through for you yet. What would you like me to remember?",
    "Coach": "Right, let's get after it — but fair warning, this is a stub reply. I'm here to keep you honest and moving, and the full coach is still being built. Tell me the goal and I'll hold it for you.",
    "Bestie": "Mate, I'm here — but this is just a stub reply for now. The real BOB is still a prototype. Tell me what's going on and I'll keep it safe.",
    "Man's Best Friend": "I'm with you, mate — loyal as ever. This is a stub reply though; the full BOB is still a prototype. What do you need?",
    "Tutor": "Good question — and here's the honest bit: this is a stub reply. The tutor BOB is still being built, so I can record your question and what's on file, but I can't teach the full lesson yet.",
    "PT": "Let's move, champion — but first, the honest bit: this is a stub reply. The PT BOB is still a prototype. Tell me the session and I'll log it.",
    "Lifestyle": "Easy does it — this is a stub reply from a prototype BOB. I can keep your notes and routines on file, but the full lifestyle companion is still being built.",
}


class BobContinuity:
    """BOB continuity layer: memory records, modes, stub replies."""

    def __init__(self, db, custodian: str = "Matt Eric Dowley") -> None:
        self.db = db
        self.custodian = custodian

    # -- Records ---------------------------------------------------------------

    def add_record(
        self, record_type: str, content: dict, mode: str = "Default"
    ) -> BobContinuityRecord:
        """Add a continuity record for the custodian."""
        if record_type not in RECORD_TYPES:
            raise ValueError(f"Unknown record type: {record_type}")
        if mode not in MODES:
            raise ValueError(f"Unknown mode: {mode}")
        record = BobContinuityRecord(
            created_at=datetime.now(timezone.utc),
            custodian=self.custodian,
            record_type=record_type,
            content_json=json.dumps(content),
            sealed=False,
            mode=mode,
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def seal_record(self, record_id: int) -> BobContinuityRecord:
        """Seal a record read-only (prior-generation records are sealed)."""
        record = self._get(record_id)
        record.sealed = True
        self.db.commit()
        self.db.refresh(record)
        return record

    def update_record(self, record_id: int, content: dict) -> BobContinuityRecord:
        """Update an unsealed record. Sealed records cannot be changed."""
        record = self._get(record_id)
        if record.sealed:
            raise GovernanceError(f"Record {record_id} is sealed and read-only.")
        record.content_json = json.dumps(content)
        self.db.commit()
        self.db.refresh(record)
        return record

    def list_records(self, limit: int = 100) -> list[BobContinuityRecord]:
        """Continuity records for the custodian, newest first."""
        return (
            self.db.query(BobContinuityRecord)
            .filter(BobContinuityRecord.custodian == self.custodian)
            .order_by(BobContinuityRecord.id.desc())
            .limit(limit)
            .all()
        )

    def _get(self, record_id: int) -> BobContinuityRecord:
        record = (
            self.db.query(BobContinuityRecord)
            .filter(BobContinuityRecord.id == record_id)
            .first()
        )
        if record is None:
            raise ValueError(f"Unknown continuity record: {record_id}")
        return record

    # -- Replies (stub only) ---------------------------------------------------

    def reply(self, prompt: str, mode: str = "Default") -> dict:
        """Return a stub reply in the requested mode.

        Prototype v0.2.0: no live model, no inference. The reply is a
        labelled stub, and the prompt is recorded as a memory record so
        nothing is silently dropped.
        """
        if mode not in MODES:
            raise ValueError(f"Unknown mode: {mode}")
        self.add_record("memory", {"prompt": prompt, "mode": mode}, mode=mode)
        return {
            "mode": mode,
            "reply": _STUB_REPLIES[mode],
            "stub": True,
            "note": "Prototype v0.2.0 stub reply — no live model.",
        }

    # -- Will Protocol (specified only) -----------------------------------------

    def will_protocol(self) -> dict:
        """Return the Will Protocol specification.

        Specified only: the protocol is recorded in the doctrine but is
        never executed by this code. This method returns the specification
        and refuses execution.
        """
        return will_protocol_spec()


def will_protocol_spec() -> dict:
    """The Will Protocol specification, without needing a database session.

    Specified only: the protocol is recorded in the doctrine but is never
    executed by this build. No handover, transfer or execution of a will
    is performed here.
    """
    return {
        "status": "specified-only",
        "executed": False,
        "note": (
            "The Will Protocol is specified in Doctrine §10 (permanence and "
            "the custodian's will across generations) but is never executed "
            "by this build. No handover, transfer or execution of a will "
            "is performed here."
        ),
    }
