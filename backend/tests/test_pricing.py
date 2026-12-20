"""Pricing engine tests: waterfall sums, determinism, bounds, errors."""

from datetime import date

import pytest

from app.services.pricing.engine import apply_waterfall, compute_price


@pytest.mark.parametrize("amount", [0.0, 0.01, 1.0, 99.99, 1000.0, 123456.78])
def test_waterfall_sums_to_input(amount):
    """Shares sum to the input within 0.02 (CI tolerance), for any amount."""
    result = apply_waterfall(amount)
    total = result.platform + result.operator + result.royalty
    assert abs(total - amount) <= 0.02
    assert result.platform >= 0 and result.operator >= 0 and result.royalty >= 0


def test_waterfall_default_shares():
    """Default provisional shares: 12% platform, 10% royalty, rest operator."""
    result = apply_waterfall(1000.0)
    assert result.platform == pytest.approx(120.0)
    assert result.royalty == pytest.approx(100.0)
    assert result.operator == pytest.approx(780.0)


def test_waterfall_negative_rejected():
    """A negative amount is rejected."""
    with pytest.raises(ValueError):
        apply_waterfall(-1.0)


def test_compute_price_deterministic():
    """Same inputs always produce the same outputs."""
    first = compute_price("test", 200.0, 10, date.today(), 0.75)
    second = compute_price("test", 200.0, 10, date.today(), 0.75)
    assert first == second


def test_compute_price_within_bounds():
    """Per-night price stays inside [base, 2x base] (the S.A.G.E. bounds)."""
    for occupancy in (0.0, 0.5, 1.0):
        result = compute_price("test", 200.0, 3, date.today(), occupancy)
        assert 200.0 <= result.per_night <= 400.0
        assert result.recommended_price == result.per_night
        assert result.total == pytest.approx(result.per_night * 3)


def test_compute_price_occupancy_scales_price():
    """Higher occupancy raises the recommended price; empty lowers it."""
    low = compute_price("test", 200.0, 10, date.today(), 0.0)
    high = compute_price("test", 200.0, 10, date.today(), 1.0)
    assert low.per_night == pytest.approx(200.0)
    assert high.per_night == pytest.approx(300.0)
    assert low.sage_decision == "PERMIT"  # 1.00x is inside the PERMIT bound
    assert high.sage_decision == "ESCALATE"  # 1.50x is above the 1.30 PERMIT bound


def test_compute_price_invalid_inputs():
    """Invalid inputs are rejected."""
    with pytest.raises(ValueError):
        compute_price("test", 0.0, 10, date.today(), 0.5)
    with pytest.raises(ValueError):
        compute_price("test", 200.0, 0, date.today(), 0.5)
    with pytest.raises(ValueError):
        compute_price("test", 200.0, 10, date.today(), 1.5)
