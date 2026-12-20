"""Pricing engine — the module CI imports directly.

Two pure, deterministic functions:

- compute_price(listing_id, base_price, nights, date, occupancy)
  returns a PricingResult object (attribute access, not a dict) whose
  .recommended_price is always > 0 for valid inputs. The engine evaluates
  caller-supplied listing economics only: it sets no BBMEDS or UNI price,
  quotes no price for any product, and no dollar figure in the doctrine
  constrains it — the doctrine's quarantine (§20) covers waterfall shares
  and price tables, which is why the waterfall shares below are
  configurable provisional modelling defaults, not locked doctrine.
- apply_waterfall(amount) splits an amount across platform / operator /
  royalty shares. Shares are configurable via the WATERFALL_PLATFORM_SHARE and
  WATERFALL_ROYALTY_SHARE environment variables (fractions, defaults 0.12
  / 0.10, from app.core.config); the operator share is the remainder.
  arithmetic guarantees the shares sum to the input within 0.02; the
  residual cent goes to the operator share.

Determinism: same inputs always produce the same outputs; no wall-clock,
no randomness, no external calls.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.core.config import cfg


@dataclass
class PricingResult:
    """Result of a pricing evaluation — attribute access, not a dict."""

    listing_id: str
    base_price: float
    nights: int
    date: date
    occupancy: float
    recommended_price: float
    per_night: float
    total: float
    sage_decision: str


# Pricing is deterministic and bounded: the per-night price moves with
# occupancy inside a fixed band, never below the base price and never
# above 2x it (the S.A.G.E. DENY bound).
_MIN_MULTIPLE = 1.0
_MAX_MULTIPLE = 2.0
_OCCUPANCY_WEIGHT = 0.5  # up to +50% at full occupancy (crosses the 1.30 PERMIT bound)


def compute_price(
    listing_id: str,
    base_price: float,
    nights: int,
    check_date: date,
    occupancy: float,
) -> PricingResult:
    """Compute a recommended per-night price for a caller-supplied listing.

    CI assertion: compute_price('test', 200.0, 10, date.today(), 0.75)
    .recommended_price > 0.
    """
    if base_price <= 0:
        raise ValueError("base_price must be positive")
    if nights <= 0:
        raise ValueError("nights must be positive")
    if not 0.0 <= occupancy <= 1.0:
        raise ValueError("occupancy must be between 0 and 1")

    multiple = _MIN_MULTIPLE + _OCCUPANCY_WEIGHT * occupancy
    multiple = min(multiple, _MAX_MULTIPLE)

    per_night = round(base_price * multiple, 2)
    total = round(per_night * nights, 2)
    return PricingResult(
        listing_id=listing_id,
        base_price=base_price,
        nights=nights,
        date=check_date,
        occupancy=occupancy,
        recommended_price=per_night,
        per_night=per_night,
        total=total,
        sage_decision="PERMIT" if multiple <= 1.30 else "ESCALATE",
    )


@dataclass
class WaterfallResult:
    """A waterfall split — attribute access, not a dict."""

    amount: float
    platform: float
    operator: float
    royalty: float

    def total(self) -> float:
        """Sum of the three shares."""
        return round(self.platform + self.operator + self.royalty, 2)


def apply_waterfall(amount: float) -> WaterfallResult:
    """Split an amount across platform / operator / royalty shares.

    CI assertion: the shares sum to the input within 0.02. Integer-cent
    arithmetic makes the sum exact to the cent; the residual cent (from
    rounding the two smaller shares) goes to the operator share.
    """
    if amount < 0:
        raise ValueError("amount must not be negative")
    cents = round(amount * 100)
    platform_cents = round(cents * cfg.waterfall_platform_share)
    royalty_cents = round(cents * cfg.waterfall_royalty_share)
    operator_cents = cents - platform_cents - royalty_cents
    return WaterfallResult(
        amount=round(amount, 2),
        platform=platform_cents / 100,
        operator=operator_cents / 100,
        royalty=royalty_cents / 100,
    )
