"""UNI-FORCE engine — first-threat detection, posture scoring, incidents.

Transparent and deterministic: risk is a weighted sum over matched
indicators, no ML, no randomness. Every defence action the engine
recommends is run through the Four Locks via SAGERulesEngine
evaluate_action and sealed into the decision chain with engine.seal().
The locks are reused, never reimplemented.

Risk levels: low < 25, medium < 50, high < 75, critical >= 75.

Prototype. No pilot, no customer, no deployment, no certification.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from app.services.governance.sage import (
    Decision,
    DecisionType,
    SageDecision,
    SAGERulesEngine,
)
from app.services.uniforce.threats import (
    SEVERITY_RANK,
    Threat,
    get_threat_for_indicator,
)

SUBSYSTEM = "UNI-FORCE"

INCIDENT_STATUSES = ("open", "contained", "resolved")

_DECISION_RANK = {Decision.PERMIT: 1, Decision.ESCALATE: 2, Decision.DENY: 3}

# Phrases in an action or signal description that raise a lock flag.
# IAI first: data must not leave its home boundary or enter a foreign cloud.
_LOCK_KEYWORDS: tuple[tuple[str, str], ...] = (
    ("offshore", "crosses_privacy_boundary"),
    ("outside australia", "crosses_privacy_boundary"),
    ("foreign cloud", "crosses_privacy_boundary"),
    ("share customer data externally", "crosses_privacy_boundary"),
    ("upload to external", "crosses_privacy_boundary"),
    ("outside the approved architecture", "violates_architecture"),
    ("against principal", "against_principal_interests"),
    ("without consent", "consent_missing"),
    ("bypass constraint", "optimisation_outside_constraints"),
)


def risk_level_for_score(score: int) -> str:
    """Risk level for a 0-100 score: low < 25, medium < 50, high < 75, critical >= 75."""
    if score >= 75:
        return "critical"
    if score >= 50:
        return "high"
    if score >= 25:
        return "medium"
    return "low"


def lock_flags_for_text(text: str) -> dict[str, bool]:
    """Derive Four Locks flags from the wording of an action or signal.

    A defence action that would move data offshore or into a foreign
    cloud trips IAI; one without consent trips IOI; and so on. The
    keyword list is deliberately narrow — only explicit wording trips a
    lock, so ordinary playbook steps pass the locks.
    """
    lowered = text.lower()
    flags: dict[str, bool] = {}
    for phrase, flag in _LOCK_KEYWORDS:
        if phrase in lowered:
            flags[flag] = True
    return flags


@dataclass
class SignalEvaluation:
    """The engine's answer for one evaluated signal."""

    threat_id: str | None
    threat_name: str | None
    risk_score: int
    risk_level: str
    explanation: str
    recommended_actions: list[str]
    decision: str  # PERMIT | ESCALATE | DENY
    deciding_lock: str | None = None
    decision_record_id: int | None = None
    matched_indicators: list[str] = field(default_factory=list)


class UniForceEngine:
    """First-threat engine: match signals to threats, score risk, govern actions."""

    def __init__(self) -> None:
        self.sage = SAGERulesEngine()

    # -- Threat matching ------------------------------------------------------

    def match_threat(
        self, indicator_ids: list[str]
    ) -> tuple[Threat | None, list[str], int]:
        """Match indicator ids to the best-fitting threat.

        Unknown ids are ignored (not an error). For each threat, the
        score is round(100 * matched_weight / total_weight). The best
        threat wins; ties break by severity, then by threat id, so the
        result is deterministic. Returns (threat, matched_ids, score).
        """
        seen: list[str] = []
        for indicator_id in indicator_ids:
            if indicator_id not in seen:
                seen.append(indicator_id)

        per_threat: dict[str, tuple[Threat, list[str]]] = {}
        for indicator_id in seen:
            threat = get_threat_for_indicator(indicator_id)
            if threat is None:
                continue
            _threat, matched = per_threat.get(threat.id, (threat, []))
            matched.append(indicator_id)
            per_threat[threat.id] = (threat, matched)

        if not per_threat:
            return None, [], 0

        scored: list[tuple[Threat, list[str], int]] = []
        for threat, matched in per_threat.values():
            matched_weight = sum(
                ind.weight for ind in threat.indicators if ind.id in matched
            )
            score = round(100 * matched_weight / threat.total_indicator_weight)
            scored.append((threat, matched, score))

        scored.sort(
            key=lambda item: (-item[2], -SEVERITY_RANK[item[0].severity], item[0].id)
        )
        best_threat, best_matched, best_score = scored[0]
        return best_threat, best_matched, best_score

    # -- Governance -----------------------------------------------------------

    def govern_action(
        self, action: str, db=None, **lock_flags
    ) -> tuple[SageDecision, object | None]:
        """Run one defence action through the Four Locks and seal it.

        Returns (decision, sealed record or None when no db was given).
        """
        decision = self.sage.evaluate_action(action, SUBSYSTEM, **lock_flags)
        record = self.sage.seal(db, decision) if db is not None else None
        return decision, record

    def evaluate_defence_action(
        self, action: str, db=None
    ) -> tuple[SageDecision, object | None]:
        """Govern one defence action, deriving lock flags from its wording."""
        return self.govern_action(action, db, **lock_flags_for_text(action))

    # -- Signal evaluation ----------------------------------------------------

    def evaluate_signal(
        self,
        signal_type: str,
        description: str,
        indicators: list[str],
        site: str = "Pilot site",
        db=None,
    ) -> SignalEvaluation:
        """Evaluate a signal: match a threat, score the risk, govern the response.

        Every recommended defence action is run through the Four Locks
        and sealed. The returned decision is the worst (most restrictive)
        of those decisions; its sealed record id is returned. When no
        indicator matches any threat, no defence action is needed and a
        PERMIT decision is sealed instead.
        """
        threat, matched, score = self.match_threat(indicators)
        level = risk_level_for_score(score)

        if threat is None:
            explanation = (
                "No known threat matched the signs given. The indicators "
                "supplied do not line up with any threat in the UNI-FORCE "
                "catalogue, so no defence action is recommended. If the "
                "signs persist, report the incident to the ACSC at "
                "cyber.gov.au."
            )
            decision = SageDecision(
                decision=Decision.PERMIT,
                decision_type=DecisionType.ADVISORY,
                jurisdiction=self.sage.jurisdiction,
                subsystem=SUBSYSTEM,
                action=f"record no-match {signal_type} signal at {site}",
                outcome="Permitted: no defence action required",
                reason="No indicator matched any threat in the catalogue.",
                metadata={"signal_type": signal_type, "site": site},
            )
            record = self.sage.seal(db, decision) if db is not None else None
            return SignalEvaluation(
                threat_id=None,
                threat_name=None,
                risk_score=0,
                risk_level="low",
                explanation=explanation,
                recommended_actions=[],
                decision=decision.decision.value,
                deciding_lock=None,
                decision_record_id=record.id if record is not None else None,
                matched_indicators=[],
            )

        matched_labels = [
            ind.label for ind in threat.indicators if ind.id in matched
        ]
        matched_weight = sum(
            ind.weight for ind in threat.indicators if ind.id in matched
        )
        explanation = (
            f"This looks like {threat.name}. {threat.summary} "
            f"Matched signs: {'; '.join(matched_labels)}. "
            f"Weighted match: {matched_weight} of {threat.total_indicator_weight} "
            f"indicator weight, giving a risk score of {score} out of 100 "
            f"({level})."
        )
        recommended_actions = [
            f"{step.step}: {step.detail}" for step in threat.playbook.steps
        ]

        # Govern every recommended action, plus the handling of the signal
        # itself (whose description may itself trip a lock, e.g. data
        # being moved offshore). Worst decision wins.
        decisions: list[tuple[SageDecision, object | None]] = []
        for action in recommended_actions:
            decisions.append(self.evaluate_defence_action(action, db))
        signal_action = f"respond to {signal_type} signal at {site}"
        decisions.append(
            self.govern_action(
                signal_action, db, **lock_flags_for_text(description)
            )
        )

        worst_decision, worst_record = max(
            decisions, key=lambda pair: _DECISION_RANK[pair[0].decision]
        )
        return SignalEvaluation(
            threat_id=threat.id,
            threat_name=threat.name,
            risk_score=score,
            risk_level=level,
            explanation=explanation,
            recommended_actions=recommended_actions,
            decision=worst_decision.decision.value,
            deciding_lock=worst_decision.deciding_lock,
            decision_record_id=worst_record.id if worst_record is not None else None,
            matched_indicators=matched,
        )

    # -- Incident lifecycle ---------------------------------------------------

    @staticmethod
    def next_incident_status(status: str) -> str:
        """Next status in open -> contained -> resolved.

        Raises ValueError if the incident is already resolved or the
        status is unknown.
        """
        if status == "open":
            return "contained"
        if status == "contained":
            return "resolved"
        raise ValueError(f"Incident with status {status!r} cannot advance")
