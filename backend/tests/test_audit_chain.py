"""Audit chain tests: append, verify, tamper detection, genesis."""

import json

from app.core.audit import GENESIS_PREV_HASH, append_to_chain, verify_chain
from app.models.records import AuditEntry


def _append(db_session, event: str) -> AuditEntry:
    return append_to_chain(
        db_session,
        AuditEntry,
        "audit",
        {
            "subsystem": "EPICOS",
            "event": event,
            "mode": "Simulation",
            "payload_json": json.dumps({"event": event}),
        },
    )


def test_empty_chain_verifies(db_session):
    """An empty chain is valid (nothing to dispute)."""
    assert verify_chain(db_session, AuditEntry, "audit") is True


def test_append_and_verify(db_session):
    """Appended entries verify; seq increments; genesis prev hash is zeroes."""
    first = _append(db_session, "boot")
    assert first.seq == 1
    assert first.prev_hash == GENESIS_PREV_HASH
    assert first.prev_hash == "0" * 64
    second = _append(db_session, "mode_change")
    assert second.seq == 2
    assert second.prev_hash == first.hash
    assert verify_chain(db_session, AuditEntry, "audit") is True


def test_tampered_hash_fails_verification(db_session):
    """Changing a stored hash breaks verification."""
    entry = _append(db_session, "boot")
    entry.hash = "0" * 64
    db_session.commit()
    assert verify_chain(db_session, AuditEntry, "audit") is False


def test_tampered_payload_fails_verification(db_session):
    """Changing the signed payload breaks verification."""
    entry = _append(db_session, "boot")
    entry.signed_payload = entry.signed_payload.replace("boot", "evil")
    db_session.commit()
    assert verify_chain(db_session, AuditEntry, "audit") is False


def test_tampered_link_fails_verification(db_session):
    """Breaking the prev_hash link breaks verification."""
    _append(db_session, "boot")
    second = _append(db_session, "mode_change")
    second.prev_hash = "f" * 64
    db_session.commit()
    assert verify_chain(db_session, AuditEntry, "audit") is False
