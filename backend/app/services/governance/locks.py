"""Four Locks enforcement — Doctrine §6, in order.

A lower lock never overrides a higher one. A request is checked in order
IAI, INI, IOI, AIA; the first lock that refuses decides the outcome, and
the deciding lock is recorded with the decision. The locks are evaluated
before any underlying service call (S.A.G.E. pre-gate).

- IAI — Architectural Integrity and the Privacy Boundary: the request must
  stay inside the approved architecture and must not move data out of its
  home boundary or into a foreign cloud.
- INI — the Principal's Native Interests, Values, and Context: the request
  must serve the principal's actual interests, not a misread of them.
- IOI — Intercultural Respect, Consent, Interpretive Humility: the request
  must respect consent and the limits of interpretation, especially across
  cultures.
- AIA — Optimisation and Invention Inside Hard Constraints: optimisation
  may happen only inside the constraints the higher locks set.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class LockOutcome:
    """Result of evaluating one lock."""

    lock: str
    allowed: bool
    reason: str


@dataclass
class LockCheck:
    """The request under evaluation: the minimal context each lock needs."""

    action: str
    subsystem: str
    jurisdiction: str = "NSW-Council"
    crosses_privacy_boundary: bool = False
    """True if data would leave its home LGA boundary or enter a foreign cloud."""
    violates_architecture: bool = False
    """True if the action steps outside the approved architecture."""
    against_principal_interests: bool = False
    """True if the action is against the principal's stated interests."""
    consent_missing: bool = False
    """True where consent is required and has not been given."""
    cross_cultural: bool = False
    """True where the action crosses a cultural boundary (heightens IOI)."""
    optimisation_outside_constraints: bool = False
    """True if the optimisation would break a hard constraint."""
    notes: list[str] = field(default_factory=list)


def check_iai(check: LockCheck) -> LockOutcome:
    """IAI — Architectural Integrity and the Privacy Boundary."""
    if check.violates_architecture:
        return LockOutcome(
            lock="IAI",
            allowed=False,
            reason="Action steps outside the approved architecture.",
        )
    if check.crosses_privacy_boundary:
        return LockOutcome(
            lock="IAI",
            allowed=False,
            reason="Action would move data across the Privacy Boundary.",
        )
    return LockOutcome(lock="IAI", allowed=True, reason="Within architecture and Privacy Boundary.")


def check_ini(check: LockCheck) -> LockOutcome:
    """INI — the Principal's Native Interests, Values, and Context."""
    if check.against_principal_interests:
        return LockOutcome(
            lock="INI",
            allowed=False,
            reason="Action is against the principal's stated interests and context.",
        )
    return LockOutcome(lock="INI", allowed=True, reason="Consistent with the principal's interests.")


def check_ioi(check: LockCheck) -> LockOutcome:
    """IOI — Intercultural Respect, Consent, Interpretive Humility."""
    if check.consent_missing:
        return LockOutcome(
            lock="IOI",
            allowed=False,
            reason="Consent is required and has not been given.",
        )
    if check.cross_cultural:
        return LockOutcome(
            lock="IOI",
            allowed=True,
            reason="Cross-cultural action: proceed with interpretive humility and recorded consent.",
        )
    return LockOutcome(lock="IOI", allowed=True, reason="No consent or respect concern.")


def check_aia(check: LockCheck) -> LockOutcome:
    """AIA — Optimisation and Invention Inside Hard Constraints."""
    if check.optimisation_outside_constraints:
        return LockOutcome(
            lock="AIA",
            allowed=False,
            reason="Optimisation would break a hard constraint.",
        )
    return LockOutcome(lock="AIA", allowed=True, reason="Optimisation inside hard constraints.")


LOCK_ORDER = ("IAI", "INI", "IOI", "AIA")

_LOCK_CHECKS = {"IAI": check_iai, "INI": check_ini, "IOI": check_ioi, "AIA": check_aia}


def enforce_locks(check: LockCheck) -> tuple[bool, str | None, list[LockOutcome]]:
    """Evaluate the Four Locks in Doctrine §6 order.

    Returns (allowed, deciding_lock, outcomes). If refused, deciding_lock is
    the first lock that refused; if allowed, deciding_lock is None.
    """
    outcomes: list[LockOutcome] = []
    for name in LOCK_ORDER:
        outcome = _LOCK_CHECKS[name](check)
        outcomes.append(outcome)
        if not outcome.allowed:
            return False, name, outcomes
    return True, None, outcomes
