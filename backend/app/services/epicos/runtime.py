"""EPIC.OS — runtime substrate, operating modes, audit chain.

Operating modes (Doctrine §9):
- Simulation: the default. All activity is simulated; nothing is live.
- Controlled-Live: a gated pilot mode. Reachable only through the same
  Production gate as Production (S.A.G.E. clearance required).
- Production: NOT reachable by a plain mode change. Switching to
  Production (or Controlled-Live) requires a S.A.G.E. clearance decision
  sealed in the decision chain; without one, set_mode raises
  ProductionEscalationRefusedError (the No-Failure Rule: safe refusal
  under uncertainty).

Every mode change and runtime event is sealed into the EPIC.OS audit
chain (ADR-001 attestation). Data residency is recorded as the Sydney
region; note the doctrine (§25 item 4): ap-southeast-2 is the AWS Sydney
commercial region, NOT GovCloud — it is recorded as a region label only,
never as a compliance claim.
"""

from __future__ import annotations

import json

from app.core.audit import append_to_chain, verify_chain
from app.core.exceptions import ProductionEscalationRefusedError
from app.models.records import AuditEntry, DecisionRecord
from app.services.governance.sage import SAGERulesEngine

DATA_RESIDENCY_REGION = "ap-southeast-2"
DATA_RESIDENCY_NOTE = (
    "AWS Sydney commercial region (ap-southeast-2). This is a region label "
    "only — it is NOT GovCloud and no compliance claim is made."
)


class OperatingMode:
    """Operating mode constants."""

    SIMULATION = "Simulation"
    CONTROLLED_LIVE = "Controlled-Live"
    PRODUCTION = "Production"

    ALL = (SIMULATION, CONTROLLED_LIVE, PRODUCTION)


class EpicosRuntime:
    """EPIC.OS runtime: mode state + audit chain.

    Mode is process-level state (a class attribute) so it survives across
    requests; audit entries and counts live in the database via the
    per-request session.
    """

    _mode = OperatingMode.SIMULATION

    def __init__(self, db) -> None:
        self.db = db
        self.sage = SAGERulesEngine()

    @property
    def mode(self) -> str:
        """Current operating mode."""
        return type(self)._mode

    @classmethod
    def reset_mode(cls) -> None:
        """Return to Simulation (used by tests)."""
        cls._mode = OperatingMode.SIMULATION

    def status(self) -> dict:
        """Runtime status snapshot."""
        return {
            "mode": self.mode,
            "data_residency": DATA_RESIDENCY_REGION,
            "data_residency_note": DATA_RESIDENCY_NOTE,
            "audit_entries": self.db.query(AuditEntry).count(),
            "decisions": self.db.query(DecisionRecord).count(),
            "chain_valid": verify_chain(self.db, AuditEntry, "audit"),
        }

    def record_event(self, subsystem: str, event: str, payload: dict | None = None) -> AuditEntry:
        """Seal one runtime event into the audit chain."""
        return append_to_chain(
            self.db,
            AuditEntry,
            "audit",
            {
                "subsystem": subsystem,
                "event": event,
                "mode": self.mode,
                "payload_json": json.dumps(payload or {}),
                # Signed context (not a typed column): the decoded payload.
                "payload": payload or {},
            },
        )

    def set_mode(self, mode: str) -> dict:
        """Request a mode change.

        Simulation is always reachable. Controlled-Live and Production
        require S.A.G.E. clearance (see set_mode_with_clearance); a plain
        request for either is refused.
        """
        if mode not in OperatingMode.ALL:
            raise ValueError(f"Unknown operating mode: {mode}")
        if mode == OperatingMode.SIMULATION:
            previous = self.mode
            type(self)._mode = mode
            self.record_event("EPICOS", "mode_change", {"from": previous, "to": mode})
            return {"mode": self.mode, "previous": previous}
        raise ProductionEscalationRefusedError(
            f"Mode '{mode}' requires a S.A.G.E. clearance decision sealed in "
            "the decision chain. Use set_mode_with_clearance() with a sealed "
            "PERMIT decision id. No live mode is claimed."
        )

    def set_mode_with_clearance(self, mode: str, clearance_decision_id: int) -> dict:
        """Switch to a gated mode with a sealed S.A.G.E. PERMIT decision.

        The clearance must be a DecisionRecord that exists in the chain and
        whose decision is PERMIT. Anything else is refused.
        """
        if mode not in (OperatingMode.CONTROLLED_LIVE, OperatingMode.PRODUCTION):
            raise ValueError(f"Mode '{mode}' does not require clearance; use set_mode().")
        record = (
            self.db.query(DecisionRecord)
            .filter(DecisionRecord.id == clearance_decision_id)
            .first()
        )
        if record is None:
            raise ProductionEscalationRefusedError(
                f"No sealed decision with id {clearance_decision_id} exists."
            )
        if record.decision != "PERMIT":
            raise ProductionEscalationRefusedError(
                f"Clearance decision {clearance_decision_id} is {record.decision}, not PERMIT."
            )
        previous = self.mode
        type(self)._mode = mode
        self.record_event(
            "EPICOS",
            "mode_change",
            {"from": previous, "to": mode, "clearance_decision_id": clearance_decision_id},
        )
        return {"mode": self.mode, "previous": previous, "clearance_decision_id": clearance_decision_id}

    def audit_trail(self, limit: int = 100) -> list[AuditEntry]:
        """Most recent audit entries, newest first."""
        return (
            self.db.query(AuditEntry)
            .order_by(AuditEntry.id.desc())
            .limit(limit)
            .all()
        )

    def verify_audit_chain(self) -> bool:
        """Verify the full EPIC.OS audit chain."""
        return verify_chain(self.db, AuditEntry, "audit")
