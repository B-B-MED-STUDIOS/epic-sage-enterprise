"""S.A.G.E. — Sovereign Autonomous Governance Engine (Doctrine §9).

AI governance. The rules engine enforces the Four Locks in Doctrine §6
order before any underlying service call, applies the Policy Gate Agent's
locked rules, and seals every decision it makes into the hash-chained
decision record (ADR-001 attestation, not mere logging).

Pricing note (Doctrine §20 quarantine): the engine evaluates prices a
caller supplies — it sets no price and quotes no price for any BBMEDS or
UNI product. The thresholds below are governance bounds on a supplied
listing price relative to its base price:

- PERMIT  : price <= 1.30 x base price
- ESCALATE: 1.30 x < price <= 2.00 x base price (human review required)
- DENY    : price > 2.00 x base price, or a non-positive price

Booking rule: guests must not exceed capacity; over-capacity is DENY.

Policy Gate Agent locked rules (Doctrine §9):
- database backup  -> ALLOW
- secret rotation  -> REVIEW (human review)
- network change   -> ESCALATE to Infrastructure Director
- data export      -> ESCALATE to Compliance Officer

Everything here is advisory-plus-gate: S.A.G.E. can permit, escalate or
deny a request, but EPIC remains advisory and presentational only — it
cannot enforce, approve, or grant access.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum

from app.core.audit import append_to_chain
from app.core.exceptions import SageBlockedError
from app.models.records import DecisionRecord
from app.services.governance.locks import LockCheck, enforce_locks

# Governance bounds on a caller-supplied listing price, relative to base.
PERMIT_MAX_MULTIPLE = 1.30
ESCALATE_MAX_MULTIPLE = 2.00


class Decision(str, Enum):
    """The three outcomes a S.A.G.E. evaluation can produce."""

    PERMIT = "PERMIT"
    ESCALATE = "ESCALATE"
    DENY = "DENY"


class DecisionType(str, Enum):
    """Doctrine §9 decision types."""

    DETERMINATION = "Determination"
    EXCEPTION = "Exception"
    ADVISORY = "Advisory"


class Jurisdiction(str, Enum):
    """Jurisdiction profiles recognised by the engine."""

    NSW_COUNCIL = "NSW-Council"
    NSW_STATE = "NSW-State"
    NATIONAL = "National"


@dataclass
class SageDecision:
    """One S.A.G.E. evaluation result."""

    decision: Decision
    decision_type: DecisionType
    jurisdiction: str
    subsystem: str
    action: str
    outcome: str
    deciding_lock: str | None = None
    reason: str = ""
    escalation_target: str | None = None
    metadata: dict = field(default_factory=dict)


# Subsystem registry: the five services S.A.G.E. governs, plus the
# governance plane itself. Status is honest — prototype, no certifications.
SUBSYSTEMS: dict[str, dict] = {
    "SAGE": {
        "name": "S.A.G.E.",
        "full_name": "Sovereign Autonomous Governance Engine",
        "description": "AI governance: policy gate, Four Locks enforcement, decision chain.",
        "status": "Prototype",
        "certification": "None",
    },
    "EPIC": {
        "name": "EPIC",
        "full_name": "EPIC",
        "description": "Event fusion, predictive routing, allocation. Advisory and presentational only.",
        "status": "Prototype",
        "certification": "None",
    },
    "EPICOS": {
        "name": "EPIC.OS",
        "full_name": "EPIC.OS",
        "description": "Runtime substrate and audit chain.",
        "status": "Prototype",
        "certification": "None",
    },
    "FLOW": {
        "name": "Flow Graph",
        "full_name": "National Flow Graph",
        "description": "Hunter-region network graph for routing and pressure analysis.",
        "status": "Prototype",
        "certification": "None",
    },
    "WORLDVIEW": {
        "name": "WORLDVIEW",
        "full_name": "WORLDVIEW",
        "description": "Operational console and summary view.",
        "status": "Prototype",
        "certification": "None",
    },
    "BOB": {
        "name": "BOB",
        "full_name": "BOB",
        "description": "Continuity of memory, identity and conscience. Prototype v0.2.0, stub replies only.",
        "status": "Prototype",
        "certification": "None",
    },
}

# Policy Gate Agent locked rules: action -> (outcome, escalation target).
# REVIEW maps to Decision.ESCALATE with a human-review note.
POLICY_GATE_RULES: dict[str, tuple[str, str | None]] = {
    "database backup": ("ALLOW", None),
    "secret rotation": ("REVIEW", None),
    "network change": ("ESCALATE", "Infrastructure Director"),
    "data export": ("ESCALATE", "Compliance Officer"),
}


class SAGERulesEngine:
    """The S.A.G.E. rules engine.

    Pure evaluation methods take no database dependency, so CI can assert
    them with zero setup. `seal()` writes a decision to the hash-chained
    decision record when a database session is supplied.
    """

    def __init__(self, jurisdiction: str = Jurisdiction.NSW_COUNCIL.value) -> None:
        self.jurisdiction = jurisdiction

    # -- Four Locks pre-gate -------------------------------------------------

    def _locks_gate(self, action: str, subsystem: str, **flags) -> SageDecision | None:
        """Run the Four Locks. Returns a DENY decision if a lock refuses, else None."""
        allowed, deciding_lock, outcomes = enforce_locks(
            LockCheck(action=action, subsystem=subsystem, **flags)
        )
        if allowed:
            return None
        refusing = next(o for o in outcomes if o.lock == deciding_lock)
        return SageDecision(
            decision=Decision.DENY,
            decision_type=DecisionType.DETERMINATION,
            jurisdiction=self.jurisdiction,
            subsystem=subsystem,
            action=action,
            outcome=f"Denied by lock {deciding_lock}",
            deciding_lock=deciding_lock,
            reason=refusing.reason,
        )

    # -- Pricing -------------------------------------------------------------

    def evaluate_pricing(
        self, base_price: float, price: float, property_id: str
    ) -> SageDecision:
        """Evaluate a caller-supplied listing price against its base price.

        PERMIT <= 1.30x, ESCALATE 1.30-2.00x, DENY > 2.00x or non-positive.
        The engine sets no price; it only governs a supplied one.
        """
        action = f"evaluate pricing for {property_id}"
        if base_price <= 0 or price <= 0:
            return SageDecision(
                decision=Decision.DENY,
                decision_type=DecisionType.DETERMINATION,
                jurisdiction=self.jurisdiction,
                subsystem="SAGE",
                action=action,
                outcome="Denied: non-positive price",
                reason="Base price and price must both be positive.",
                metadata={"base_price": base_price, "price": price},
            )
        multiple = price / base_price
        if multiple <= PERMIT_MAX_MULTIPLE:
            decision, outcome = Decision.PERMIT, "Permitted"
        elif multiple <= ESCALATE_MAX_MULTIPLE:
            decision, outcome = Decision.ESCALATE, "Escalated for human review"
        else:
            decision, outcome = Decision.DENY, "Denied: price exceeds governance bound"
        return SageDecision(
            decision=decision,
            decision_type=DecisionType.DETERMINATION,
            jurisdiction=self.jurisdiction,
            subsystem="SAGE",
            action=action,
            outcome=outcome,
            reason=f"Price {price} is {multiple:.2f}x base price {base_price}.",
            metadata={"base_price": base_price, "price": price, "multiple": round(multiple, 4)},
        )

    # -- Booking -------------------------------------------------------------

    def evaluate_booking(self, property_id: str, guests: int, capacity: int) -> SageDecision:
        """Evaluate a booking: guests must not exceed capacity."""
        action = f"evaluate booking for {property_id}"
        if guests > capacity:
            return SageDecision(
                decision=Decision.DENY,
                decision_type=DecisionType.DETERMINATION,
                jurisdiction=self.jurisdiction,
                subsystem="SAGE",
                action=action,
                outcome="Denied: guests exceed capacity",
                reason=f"{guests} guests exceeds capacity {capacity}.",
                metadata={"guests": guests, "capacity": capacity},
            )
        return SageDecision(
            decision=Decision.PERMIT,
            decision_type=DecisionType.DETERMINATION,
            jurisdiction=self.jurisdiction,
            subsystem="SAGE",
            action=action,
            outcome="Permitted",
            reason=f"{guests} guests within capacity {capacity}.",
            metadata={"guests": guests, "capacity": capacity},
        )

    # -- Policy Gate Agent ----------------------------------------------------

    def evaluate_action(self, action: str, subsystem: str, **lock_flags) -> SageDecision:
        """Full governance path for an operational action: Four Locks first,
        then the Policy Gate Agent's locked rules. Unknown actions escalate
        for human review (No-Failure Rule: safe refusal under uncertainty)."""
        blocked = self._locks_gate(action, subsystem, **lock_flags)
        if blocked is not None:
            return blocked

        outcome, target = POLICY_GATE_RULES.get(action.lower(), ("ESCALATE", None))
        if outcome == "ALLOW":
            return SageDecision(
                decision=Decision.PERMIT,
                decision_type=DecisionType.DETERMINATION,
                jurisdiction=self.jurisdiction,
                subsystem=subsystem,
                action=action,
                outcome="Permitted by Policy Gate Agent",
                reason=f"Locked rule: {action} -> ALLOW.",
            )
        if outcome == "REVIEW":
            return SageDecision(
                decision=Decision.ESCALATE,
                decision_type=DecisionType.EXCEPTION,
                jurisdiction=self.jurisdiction,
                subsystem=subsystem,
                action=action,
                outcome="Escalated for human review",
                reason=f"Locked rule: {action} -> REVIEW.",
            )
        return SageDecision(
            decision=Decision.ESCALATE,
            decision_type=DecisionType.EXCEPTION,
            jurisdiction=self.jurisdiction,
            subsystem=subsystem,
            action=action,
            outcome="Escalated to " + (target or "human review"),
            escalation_target=target,
            reason=f"Locked rule: {action} -> ESCALATE to {target or 'human review'}.",
        )

    # -- Sealing --------------------------------------------------------------

    def seal(self, db, decision: SageDecision) -> DecisionRecord:
        """Seal a decision into the hash-chained decision record and return it.

        Raises ChainCompromisedError if the existing chain does not verify.
        """
        payload = {
            "decision_type": decision.decision_type.value,
            "jurisdiction": decision.jurisdiction,
            "subsystem": decision.subsystem,
            "action": decision.action,
            "outcome": decision.outcome,
            "decision": decision.decision.value,
            "deciding_lock": decision.deciding_lock,
            # Signed context (not typed columns): kept in the sealed payload.
            "reason": decision.reason,
            "escalation_target": decision.escalation_target,
            "metadata": decision.metadata,
            # Typed column: the structured metadata, as JSON text.
            "metadata_json": json.dumps(decision.metadata),
        }
        return append_to_chain(db, DecisionRecord, "decision", payload)

    # -- Registry -------------------------------------------------------------

    def subsystem_status(self, name: str) -> dict:
        """Return a subsystem's registry entry, or raise for unknown names."""
        entry = SUBSYSTEMS.get(name.upper())
        if entry is None:
            raise SageBlockedError(f"Unknown subsystem: {name}")
        return {"key": name.upper(), **entry}

    def list_subsystems(self) -> list[dict]:
        """Return the full subsystem registry."""
        return [{"key": key, **entry} for key, entry in SUBSYSTEMS.items()]
