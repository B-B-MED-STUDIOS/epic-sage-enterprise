"""Deployment model — the locked deployment shape (Doctrine §11).

Locked: 1 UNI-SPHERE + 10 hand units per LGA. Scale: 538 LGAs base case,
567 upper bound. Rollout starts in the Hunter / Newcastle / Lake
Macquarie area.

Honesty rules enforced here:
- Every LGA starts as "planned" with ZERO deployed. Nothing in this
  module claims a deployment.
- `deploy()` refuses: a deployment requires a gated pilot clearance, and
  none is recorded in this build. The refusal is explicit, not silent.
- `scale_model()` is a planning model only: it multiplies the locked
  per-LGA shape by a count and labels the result "not a forecast, not a
  commitment, no deployment claimed". No dollar figure appears anywhere.
"""

from __future__ import annotations

from app.core.exceptions import GovernanceError
from app.data.deployment_seed import HUNTER_LGAS
from app.models.records import LgaDeployment

SPHERES_PER_LGA = 1
HAND_UNITS_PER_LGA = 10
LGA_BASE_CASE = 538
LGA_UPPER_BOUND = 567


def plan_lga(db, lga_name: str, region: str = "Hunter") -> LgaDeployment:
    """Record an LGA as planned (1 sphere + 10 hand units, zero deployed)."""
    existing = (
        db.query(LgaDeployment).filter(LgaDeployment.lga_name == lga_name).first()
    )
    if existing is not None:
        return existing
    record = LgaDeployment(
        lga_name=lga_name,
        region=region,
        status="planned",
        spheres_planned=SPHERES_PER_LGA,
        hand_units_planned=HAND_UNITS_PER_LGA,
        spheres_deployed=0,
        hand_units_deployed=0,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def seed_hunter(db) -> list[LgaDeployment]:
    """Seed the Hunter LGAs as planned (idempotent)."""
    return [plan_lga(db, item["lga_name"], item["region"]) for item in HUNTER_LGAS]


def list_deployments(db) -> list[LgaDeployment]:
    """All deployment records, ordered by LGA name."""
    return db.query(LgaDeployment).order_by(LgaDeployment.lga_name).all()


def deploy(db, lga_name: str) -> dict:
    """Refuse a deployment: no gated pilot clearance is recorded.

    This is deliberate. A deployment is a real-world claim; the build
    records intent (planned) and refuses to mark anything deployed until
    a pilot gate grants clearance through a path this build does not
    implement yet.
    """
    record = db.query(LgaDeployment).filter(LgaDeployment.lga_name == lga_name).first()
    if record is None:
        raise GovernanceError(f"Unknown LGA: {lga_name}")
    return {
        "lga": lga_name,
        "status": "refused",
        "reason": (
            "No gated pilot clearance is recorded. Deployment is refused "
            "until a pilot gate grants clearance; nothing is marked deployed."
        ),
    }


def scale_model(lga_count: int) -> dict:
    """Planning model: the locked per-LGA shape multiplied by a count.

    Not a forecast, not a commitment, no deployment claimed, no dollar
    figure. The count is capped at the doctrine's upper bound (567).
    """
    if lga_count < 0:
        raise ValueError("lga_count must not be negative")
    if lga_count > LGA_UPPER_BOUND:
        raise ValueError(f"lga_count exceeds the doctrine upper bound ({LGA_UPPER_BOUND})")
    return {
        "lgas": lga_count,
        "spheres": lga_count * SPHERES_PER_LGA,
        "hand_units": lga_count * HAND_UNITS_PER_LGA,
        "base_case_lgas": LGA_BASE_CASE,
        "upper_bound_lgas": LGA_UPPER_BOUND,
        "note": (
            "Planning model only — the locked per-LGA shape (1 UNI-SPHERE + "
            "10 hand units) multiplied by a count. Not a forecast, not a "
            "commitment, no deployment claimed, no dollar figure."
        ),
    }
