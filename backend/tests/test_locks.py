"""Four Locks tests: order, individual refusals, and the deciding lock."""

from app.services.governance.locks import (
    LOCK_ORDER,
    LockCheck,
    enforce_locks,
)


def test_lock_order_is_doctrine_section_6():
    """Locks are evaluated IAI, INI, IOI, AIA — lower never overrides higher."""
    assert LOCK_ORDER == ("IAI", "INI", "IOI", "AIA")


def test_clean_request_passes_all_locks():
    """A request with no concerns is allowed with no deciding lock."""
    allowed, deciding_lock, outcomes = enforce_locks(
        LockCheck(action="read summary", subsystem="WORLDVIEW")
    )
    assert allowed is True
    assert deciding_lock is None
    assert [o.lock for o in outcomes] == ["IAI", "INI", "IOI", "AIA"]
    assert all(o.allowed for o in outcomes)


def test_each_lock_can_refuse():
    """Each lock refuses on its own flag."""
    cases = [
        ({"violates_architecture": True}, "IAI"),
        ({"crosses_privacy_boundary": True}, "IAI"),
        ({"against_principal_interests": True}, "INI"),
        ({"consent_missing": True}, "IOI"),
        ({"optimisation_outside_constraints": True}, "AIA"),
    ]
    for flags, expected_lock in cases:
        allowed, deciding_lock, _ = enforce_locks(
            LockCheck(action="test", subsystem="EPIC", **flags)
        )
        assert allowed is False
        assert deciding_lock == expected_lock


def test_higher_lock_decides_first():
    """When two locks would refuse, the higher one decides."""
    allowed, deciding_lock, outcomes = enforce_locks(
        LockCheck(
            action="test",
            subsystem="EPIC",
            crosses_privacy_boundary=True,  # IAI
            consent_missing=True,  # IOI
        )
    )
    assert allowed is False
    assert deciding_lock == "IAI"
    # IOI was never evaluated: the chain stops at the first refusal.
    assert [o.lock for o in outcomes] == ["IAI"]


def test_cross_cultural_passes_with_humility_note():
    """A cross-cultural action passes IOI with the humility note recorded."""
    allowed, deciding_lock, outcomes = enforce_locks(
        LockCheck(action="test", subsystem="EPIC", cross_cultural=True)
    )
    assert allowed is True
    assert deciding_lock is None
    ioi = next(o for o in outcomes if o.lock == "IOI")
    assert "humility" in ioi.reason.lower()
