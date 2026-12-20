#!/usr/bin/env python3
"""Sovereign boot validation for EPIC // S.A.G.E.

Run by the Sovereign CI "Sovereign boot validation" step. Kept as a real
file (not inline `python -c` in YAML) because inline Python in a YAML block
scalar breaks on indentation — the class of failure that kept this CI red.
"""

import os
import sys
from datetime import date
from pathlib import Path

# The script is run as `python scripts/sovereign_boot_check.py` from
# backend/, which puts backend/scripts/ — not backend/ — on sys.path,
# so `import app` fails without this. Insert backend/ first.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.setdefault("AUDIT_SIGNING_KEY", "test_" + "a" * 64)

from app.core.config import cfg  # noqa: F401  (import itself is the check that config loads)
from app.services.governance.sage import Decision, SAGERulesEngine
from app.services.pricing.engine import apply_waterfall, compute_price


def main() -> None:
    # Waterfall integrity
    w = apply_waterfall(1000.0)
    assert abs(w.platform + w.operator + w.royalty - 1000.0) < 0.02, "Waterfall violation"

    # Pricing determinism
    r = compute_price("test", 200.0, 10, date.today(), 0.75)
    assert r.recommended_price > 0, "Pricing engine failed"

    # S.A.G.E rules engine
    sage = SAGERulesEngine()
    assert sage.evaluate_pricing(200, 250, "p1").decision == Decision.PERMIT
    assert sage.evaluate_pricing(200, 300, "p1").decision == Decision.ESCALATE
    assert sage.evaluate_booking("p1", 11, 10).decision == Decision.DENY

    print("SOVEREIGN BOOT: ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
