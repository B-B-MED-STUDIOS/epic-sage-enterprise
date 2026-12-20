"""Register tests: 85 positions, annex hierarchy, locked deployment terms."""

from app.data.register import ANNEXES, get_position, list_positions, positions_by_family


def test_register_has_85_positions():
    """The register holds exactly 85 positions, numbered 1-85."""
    positions = list_positions()
    assert len(positions) == 85
    assert [p["number"] for p in positions] == list(range(1, 86))


def test_locked_deployment_positions():
    """Positions 23, 24, 29, 30 and 36 carry the locked deployment terms."""
    for number in (23, 24, 29, 30, 36):
        position = get_position(number)
        assert position is not None
        assert "10 hand units" in position["notes"]
        assert "1" in position["notes"] or "Locked" in position["notes"]


def test_unknown_position_returns_none():
    """Position 0 and 86 do not exist."""
    assert get_position(0) is None
    assert get_position(86) is None


def test_positions_by_family():
    """Family filtering works (case-insensitive)."""
    governance = positions_by_family("Governance")
    assert len(governance) >= 4
    assert all(p["family"] == "Governance" for p in governance)
    assert positions_by_family("governance") == governance
    assert positions_by_family("No Such Family") == []


def test_annex_hierarchy():
    """Eight annex series from the root doctrine to the legacy archive."""
    assert len(ANNEXES) == 8
    series = [a["series"] for a in ANNEXES]
    assert series[0] == "Root Doctrine"
    assert series[-1] == "Legacy Archive"
    root = ANNEXES[0]
    assert "MD-00" in root["codes"]
    assert "A-01" in ANNEXES[1]["codes"] and "A-05" in ANNEXES[1]["codes"]
