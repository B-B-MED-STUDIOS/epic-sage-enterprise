"""Hash-chained audit infrastructure (ADR-001: attestation, not logging).

Every governed decision produces a sealed receipt: a sequence number, a
timestamp, the inputs, the policy/rule applied, the deciding lock, the
operator identity, and an HMAC-SHA256 hash chained to the previous entry's
hash. The chain is backend-authoritative truth: verification recomputes every
hash and the linkage; any mismatch means the chain is compromised and
governed actions must refuse (No-Failure Rule).

Design notes:
- Each chain row stores the exact canonical bytes that were signed
  (`signed_payload`). Verification recomputes HMAC over those stored bytes,
  so verification never depends on re-deriving typed columns.
- `seq` is monotonic per chain table starting at 1; the genesis row's
  `prev_hash` is 64 zeroes.
- Timestamps are timezone-aware (blocker R4: no naive datetimes).
"""

import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.security import hmac_hex

GENESIS_PREV_HASH = "0" * 64


def canonical_json(obj: object) -> bytes:
    """Canonical JSON encoding: sorted keys, tight separators, UTF-8."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode(
        "utf-8"
    )


def utcnow() -> datetime:
    """Timezone-aware UTC now (never datetime.utcnow())."""
    return datetime.now(timezone.utc)


def append_to_chain(
    session: Session,
    model: type,
    domain: str,
    payload: dict,
) -> object:
    """Append one entry to a hash chain table and commit it.

    `model` must expose columns: seq, created_at, prev_hash, hash,
    signed_payload, plus whatever typed columns the caller also sets via
    `payload`. The signed payload is the canonical JSON of the payload plus
    seq / created_at / prev_hash, so the signature covers the full record.
    """
    last = session.query(model).order_by(model.seq.desc()).first()
    seq = (last.seq + 1) if last is not None else 1
    prev_hash = last.hash if last is not None else GENESIS_PREV_HASH
    created_at = utcnow()

    signed = {"domain": domain, "seq": seq, "created_at": created_at.isoformat(),
              "prev_hash": prev_hash, **payload}
    signed_bytes = canonical_json(signed)
    entry_hash = hmac_hex(domain, signed_bytes)

    row = model(
        seq=seq,
        created_at=created_at,
        prev_hash=prev_hash,
        hash=entry_hash,
        signed_payload=signed_bytes.decode("utf-8"),
    )
    for key, value in payload.items():
        if hasattr(row, key):
            setattr(row, key, value)
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def verify_chain(session: Session, model: type, domain: str) -> bool:
    """Recompute a whole chain. True only if every link verifies."""
    rows = session.query(model).order_by(model.seq.asc()).all()
    expected_seq = 1
    prev_hash = GENESIS_PREV_HASH
    for row in rows:
        if row.seq != expected_seq:
            return False
        if row.prev_hash != prev_hash:
            return False
        expected = hmac_hex(domain, row.signed_payload.encode("utf-8"))
        if row.hash != expected:
            return False
        prev_hash = row.hash
        expected_seq += 1
    return True


def build_attestation(
    *,
    action: str,
    decision: str,
    policy_or_rule: str,
    inputs: dict,
    deciding_lock: str | None,
    operator: str,
    audit_reference: str,
) -> dict:
    """Build the sealed-receipt (attestation) shape for a governed action.

    Doctrine §7: attestation binds identity, policy and authority at the
    moment of execution. This dict is what the API returns alongside the
    persisted chain entry id.
    """
    return {
        "action": action,
        "decision": decision,
        "policy_or_rule": policy_or_rule,
        "inputs": inputs,
        "deciding_lock": deciding_lock,
        "operator": operator,
        "timestamp": utcnow().isoformat(),
        "audit_reference": audit_reference,
    }
