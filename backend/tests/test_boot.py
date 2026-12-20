"""CI boot assertions — replicated VERBATIM from .github/workflows/ci.yml
(backend-test job). If CI changes, this test must change with it.
"""

from datetime import date

from app.core.config import cfg
from app.services.governance.sage import Decision, SAGERulesEngine
from app.services.pricing.engine import apply_waterfall, compute_price


def test_ci_boot_assertions():
    """The exact assertions CI runs after installing requirements."""
    # Config import (CI: `from app.core.config import cfg`).
    assert cfg is not None
    assert cfg.database_url.startswith("sqlite")

    # Waterfall: shares sum to the input within 0.02.
    result = apply_waterfall(1000.0)
    assert abs(result.platform + result.operator + result.royalty - 1000.0) <= 0.02

    # Pricing: recommended price is positive and attribute-accessible.
    assert compute_price("test", 200.0, 10, date.today(), 0.75).recommended_price > 0

    # S.A.G.E. pricing bounds.
    assert (
        SAGERulesEngine().evaluate_pricing(200, 250, "p1").decision == Decision.PERMIT
    )
    assert (
        SAGERulesEngine().evaluate_pricing(200, 300, "p1").decision
        == Decision.ESCALATE
    )

    # S.A.G.E. booking: over capacity is DENY.
    assert SAGERulesEngine().evaluate_booking("p1", 11, 10).decision == Decision.DENY
