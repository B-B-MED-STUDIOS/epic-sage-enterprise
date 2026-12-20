"""AGE — Accommodation Governance Engine (Doctrine §5 / §9).

Housing, tenancy and civic governance. AGE is a separate domain from
S.A.G.E. (AI governance): it governs accommodation workflows — tenancy,
emergency accommodation continuity, and housing operations — under the
same Four Locks, enforced in Doctrine §6 order. The name "Accommodation
Governance Engine" is the BOB-advised provisional expansion; the retired
"Sovereign Architectural Governance Engine" expansion must not be used.

AGE decisions are advisory and recorded in the same decision chain as
S.A.G.E. decisions, distinguished by subsystem "AGE".
"""

from __future__ import annotations

from dataclasses import dataclass

from app.services.governance.locks import LockCheck, enforce_locks
from app.services.governance.sage import Decision, DecisionType


@dataclass
class AgeDecision:
    """One AGE evaluation result."""

    decision: Decision
    decision_type: DecisionType
    action: str
    outcome: str
    deciding_lock: str | None = None
    reason: str = ""


# Tenancy governance bounds. These govern caller-supplied tenancy data only;
# AGE sets no rent, fee or price.
MAX_OCCUPANTS_PER_BEDROOM = 2
MAX_RENT_INCREASE_MULTIPLE = 1.10  # caller-supplied rent change bound


class AgeEngine:
    """Accommodation governance: tenancy and emergency accommodation."""

    def __init__(self, jurisdiction: str = "NSW-Council") -> None:
        self.jurisdiction = jurisdiction

    def _locks_gate(self, action: str, **flags) -> AgeDecision | None:
        allowed, deciding_lock, outcomes = enforce_locks(
            LockCheck(action=action, subsystem="AGE", **flags)
        )
        if allowed:
            return None
        refusing = next(o for o in outcomes if o.lock == deciding_lock)
        return AgeDecision(
            decision=Decision.DENY,
            decision_type=DecisionType.DETERMINATION,
            action=action,
            outcome=f"Denied by lock {deciding_lock}",
            deciding_lock=deciding_lock,
            reason=refusing.reason,
        )

    def evaluate_tenancy(
        self, occupants: int, bedrooms: int, **lock_flags
    ) -> AgeDecision:
        """Evaluate a tenancy: occupants must not exceed the per-bedroom bound."""
        action = "evaluate tenancy occupancy"
        blocked = self._locks_gate(action, **lock_flags)
        if blocked is not None:
            return blocked
        capacity = bedrooms * MAX_OCCUPANTS_PER_BEDROOM
        if occupants > capacity:
            return AgeDecision(
                decision=Decision.DENY,
                decision_type=DecisionType.DETERMINATION,
                action=action,
                outcome="Denied: occupants exceed tenancy bound",
                reason=f"{occupants} occupants exceeds {capacity} for {bedrooms} bedrooms.",
            )
        return AgeDecision(
            decision=Decision.PERMIT,
            decision_type=DecisionType.DETERMINATION,
            action=action,
            outcome="Permitted",
            reason=f"{occupants} occupants within {capacity} for {bedrooms} bedrooms.",
        )

    def evaluate_rent_change(
        self, current_rent: float, proposed_rent: float, **lock_flags
    ) -> AgeDecision:
        """Evaluate a caller-supplied rent change against the governance bound.

        PERMIT <= 1.10x current rent; anything higher escalates for human
        review. AGE sets no rent.
        """
        action = "evaluate rent change"
        blocked = self._locks_gate(action, **lock_flags)
        if blocked is not None:
            return blocked
        if current_rent <= 0 or proposed_rent <= 0:
            return AgeDecision(
                decision=Decision.DENY,
                decision_type=DecisionType.DETERMINATION,
                action=action,
                outcome="Denied: non-positive rent",
                reason="Current and proposed rent must both be positive.",
            )
        multiple = proposed_rent / current_rent
        if multiple <= MAX_RENT_INCREASE_MULTIPLE:
            return AgeDecision(
                decision=Decision.PERMIT,
                decision_type=DecisionType.DETERMINATION,
                action=action,
                outcome="Permitted",
                reason=f"Proposed rent is {multiple:.2f}x current rent.",
            )
        return AgeDecision(
            decision=Decision.ESCALATE,
            decision_type=DecisionType.EXCEPTION,
            action=action,
            outcome="Escalated for human review",
            reason=f"Proposed rent is {multiple:.2f}x current rent, above the 1.10x bound.",
        )

    def evaluate_emergency_accommodation(
        self, people: int, beds_available: int, **lock_flags
    ) -> AgeDecision:
        """Emergency accommodation continuity: never deny on capacity alone —
        over-capacity escalates for human triage, it does not refuse shelter.
        """
        action = "evaluate emergency accommodation"
        blocked = self._locks_gate(action, **lock_flags)
        if blocked is not None:
            return blocked
        if people <= beds_available:
            return AgeDecision(
                decision=Decision.PERMIT,
                decision_type=DecisionType.DETERMINATION,
                action=action,
                outcome="Permitted",
                reason=f"{people} people within {beds_available} beds available.",
            )
        return AgeDecision(
            decision=Decision.ESCALATE,
            decision_type=DecisionType.EXCEPTION,
            action=action,
            outcome="Escalated for human triage",
            reason=(
                f"{people} people exceeds {beds_available} beds available; "
                "human triage required — shelter is never refused by the engine."
            ),
        )
