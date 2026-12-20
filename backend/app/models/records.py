"""SQLAlchemy models — the persisted record of the platform.

Chain tables (DecisionRecord, AuditEntry) carry the ADR-001 attestation
fields: seq, timezone-aware created_at, prev_hash, hash, signed_payload.
Operational tables (EpicEvent, Allocation, LgaDeployment,
BobContinuityRecord) carry the working state. All timestamps are
timezone-aware (blocker R4).
"""

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text

from app.core.database import Base


class DecisionRecord(Base):
    """One sealed S.A.G.E. (or AGE) decision receipt — the decision chain."""

    __tablename__ = "decision_records"

    id = Column(Integer, primary_key=True, index=True)
    seq = Column(Integer, nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    decision_type = Column(String(32), nullable=False)  # Determination/Exception/Advisory
    jurisdiction = Column(String(32), nullable=False)
    subsystem = Column(String(64), nullable=False)
    action = Column(String(256), nullable=False)
    outcome = Column(String(256), nullable=False)
    decision = Column(String(16), nullable=True)  # PERMIT / ESCALATE / DENY
    deciding_lock = Column(String(8), nullable=True)  # IAI / INI / IOI / AIA
    metadata_json = Column(Text, nullable=True)
    prev_hash = Column(String(64), nullable=False)
    hash = Column(String(64), nullable=False)
    signed_payload = Column(Text, nullable=False)


class AuditEntry(Base):
    """One sealed EPIC.OS audit-chain entry."""

    __tablename__ = "audit_entries"

    id = Column(Integer, primary_key=True, index=True)
    seq = Column(Integer, nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    subsystem = Column(String(64), nullable=False)
    event = Column(String(128), nullable=False)
    mode = Column(String(32), nullable=False)
    payload_json = Column(Text, nullable=True)
    prev_hash = Column(String(64), nullable=False)
    hash = Column(String(64), nullable=False)
    signed_payload = Column(Text, nullable=False)


class EpicEvent(Base):
    """An ingested EPIC event (event fusion input)."""

    __tablename__ = "epic_events"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    node_id = Column(String(32), nullable=False, index=True)
    event_type = Column(String(32), nullable=False)
    value = Column(Float, nullable=False)
    source = Column(String(64), nullable=False, default="system")
    pressure_after = Column(Float, nullable=False)


class Allocation(Base):
    """A resource allocation approved under S.A.G.E. clearance."""

    __tablename__ = "allocations"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    from_node = Column(String(32), nullable=False)
    to_node = Column(String(32), nullable=False)
    resource_type = Column(String(64), nullable=False)
    quantity = Column(Float, nullable=False)
    priority = Column(Integer, nullable=False, default=1)
    sage_decision_id = Column(String(64), nullable=True)


class LgaDeployment(Base):
    """One LGA's deployment record under the deployment lock.

    Locked: 1 UNI-SPHERE + 10 hand units per LGA (Doctrine §11).
    Status is "planned" until a gated pilot says otherwise; nothing here
    claims a deployment.
    """

    __tablename__ = "lga_deployments"

    id = Column(Integer, primary_key=True, index=True)
    lga_name = Column(String(128), nullable=False, unique=True)
    region = Column(String(64), nullable=False, default="Hunter")
    status = Column(String(32), nullable=False, default="planned")
    spheres_planned = Column(Integer, nullable=False, default=1)
    hand_units_planned = Column(Integer, nullable=False, default=10)
    spheres_deployed = Column(Integer, nullable=False, default=0)
    hand_units_deployed = Column(Integer, nullable=False, default=0)


class BobContinuityRecord(Base):
    """One BOB continuity record (memory / attestation / handover).

    BOB holds memory, identity and conscience across time (Doctrine §10).
    Records belonging to prior generations are sealed read-only. No biometric
    content is ever stored: S.A.G.E. sees events and authorisation records
    only.
    """

    __tablename__ = "bob_continuity_records"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    custodian = Column(String(128), nullable=False)
    record_type = Column(String(32), nullable=False)  # memory | attestation | handover
    content_json = Column(Text, nullable=False)
    sealed = Column(Boolean, nullable=False, default=False)
    mode = Column(String(32), nullable=False, default="Default")
