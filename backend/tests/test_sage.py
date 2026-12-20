"""S.A.G.E. rules engine tests: pricing bounds, booking, policy gate, sealing."""

from app.core.audit import verify_chain
from app.models.records import DecisionRecord
from app.services.governance.sage import (
    POLICY_GATE_RULES,
    Decision,
    DecisionType,
    SAGERulesEngine,
)


def test_pricing_bounds():
    """PERMIT <= 1.30x, ESCALATE 1.30-2.00x, DENY > 2.00x or non-positive."""
    engine = SAGERulesEngine()
    assert engine.evaluate_pricing(200, 200, "p1").decision == Decision.PERMIT
    assert engine.evaluate_pricing(200, 260, "p1").decision == Decision.PERMIT  # 1.30x
    assert engine.evaluate_pricing(200, 261, "p1").decision == Decision.ESCALATE
    assert engine.evaluate_pricing(200, 400, "p1").decision == Decision.ESCALATE  # 2.00x
    assert engine.evaluate_pricing(200, 401, "p1").decision == Decision.DENY
    assert engine.evaluate_pricing(200, 0, "p1").decision == Decision.DENY
    assert engine.evaluate_pricing(0, 200, "p1").decision == Decision.DENY


def test_booking_bounds():
    """Guests within capacity permit; over capacity denies; equal permits."""
    engine = SAGERulesEngine()
    assert engine.evaluate_booking("p1", 10, 10).decision == Decision.PERMIT
    assert engine.evaluate_booking("p1", 9, 10).decision == Decision.PERMIT
    assert engine.evaluate_booking("p1", 11, 10).decision == Decision.DENY


def test_policy_gate_locked_rules():
    """The four locked Policy Gate Agent rules (Doctrine §9)."""
    assert POLICY_GATE_RULES["database backup"] == ("ALLOW", None)
    assert POLICY_GATE_RULES["secret rotation"] == ("REVIEW", None)
    assert POLICY_GATE_RULES["network change"] == ("ESCALATE", "Infrastructure Director")
    assert POLICY_GATE_RULES["data export"] == ("ESCALATE", "Compliance Officer")

    engine = SAGERulesEngine()
    backup = engine.evaluate_action("database backup", "EPICOS")
    assert backup.decision == Decision.PERMIT
    rotation = engine.evaluate_action("secret rotation", "EPICOS")
    assert rotation.decision == Decision.ESCALATE
    network = engine.evaluate_action("network change", "EPICOS")
    assert network.decision == Decision.ESCALATE
    assert network.escalation_target == "Infrastructure Director"
    export = engine.evaluate_action("data export", "EPICOS")
    assert export.decision == Decision.ESCALATE
    assert export.escalation_target == "Compliance Officer"


def test_unknown_action_escalates():
    """No-Failure Rule: an unknown action escalates for human review."""
    decision = SAGERulesEngine().evaluate_action("do something unlisted", "EPIC")
    assert decision.decision == Decision.ESCALATE
    assert decision.decision_type == DecisionType.EXCEPTION


def test_lock_refusal_blocks_action():
    """A Four Locks refusal denies the action and names the deciding lock."""
    decision = SAGERulesEngine().evaluate_action(
        "move records offshore", "EPIC", crosses_privacy_boundary=True
    )
    assert decision.decision == Decision.DENY
    assert decision.deciding_lock == "IAI"

    decision = SAGERulesEngine().evaluate_action(
        "share without consent", "EPIC", consent_missing=True
    )
    assert decision.decision == Decision.DENY
    assert decision.deciding_lock == "IOI"


def test_seal_writes_verifiable_chain(db_session):
    """Sealed decisions land in a hash chain that verifies."""
    engine = SAGERulesEngine()
    decision = engine.evaluate_pricing(200, 250, "p1")
    record = engine.seal(db_session, decision)
    assert record.seq == 1
    assert record.decision == "PERMIT"
    assert record.prev_hash == "0" * 64
    assert verify_chain(db_session, DecisionRecord, "decision") is True

    second = engine.evaluate_booking("p1", 11, 10)
    record2 = engine.seal(db_session, second)
    assert record2.seq == 2
    assert record2.prev_hash == record.hash
    assert verify_chain(db_session, DecisionRecord, "decision") is True


def test_subsystem_registry():
    """The five services plus BOB are registered; unknown names are refused."""
    engine = SAGERulesEngine()
    keys = {s["key"] for s in engine.list_subsystems()}
    assert {"SAGE", "EPIC", "EPICOS", "FLOW", "WORLDVIEW", "BOB"} <= keys
    assert engine.subsystem_status("sage")["full_name"] == (
        "Sovereign Autonomous Governance Engine"
    )
    import pytest

    with pytest.raises(Exception):
        engine.subsystem_status("nope")
