"""Deployment model tests: the lock, the scale model, refusal to deploy."""

import pytest

from app.services.deployment.model import (
    LGA_BASE_CASE,
    LGA_UPPER_BOUND,
    deploy,
    list_deployments,
    plan_lga,
    scale_model,
    seed_hunter,
)


def test_scale_model_base_and_upper():
    """Base case 538 LGAs, upper bound 567; 1 sphere + 10 units each."""
    base = scale_model(LGA_BASE_CASE)
    assert base["lgas"] == 538
    assert base["spheres"] == 538
    assert base["hand_units"] == 5380
    assert "not a forecast" in base["note"].lower()

    upper = scale_model(LGA_UPPER_BOUND)
    assert upper["spheres"] == 567
    assert upper["hand_units"] == 5670


def test_scale_model_rejects_out_of_bounds():
    """Above the upper bound or below zero is rejected."""
    with pytest.raises(ValueError):
        scale_model(568)
    with pytest.raises(ValueError):
        scale_model(-1)


def test_plan_lga_is_idempotent(db_session):
    """Planning the same LGA twice returns the same record, still planned."""
    first = plan_lga(db_session, "Newcastle")
    second = plan_lga(db_session, "Newcastle")
    assert first.id == second.id
    assert first.status == "planned"
    assert first.spheres_planned == 1
    assert first.hand_units_planned == 10
    assert first.spheres_deployed == 0
    assert first.hand_units_deployed == 0


def test_seed_hunter_plans_six_lgas(db_session):
    """The Hunter seed plans six LGAs, none deployed."""
    records = seed_hunter(db_session)
    assert len(records) == 6
    assert {r.lga_name for r in records} == {
        "Newcastle",
        "Lake Macquarie",
        "Maitland",
        "Cessnock",
        "Singleton",
        "Muswellbrook",
    }
    assert all(r.spheres_deployed == 0 for r in records)
    assert len(list_deployments(db_session)) == 6


def test_deploy_is_refused(db_session):
    """Deployment is refused: no gated pilot clearance is recorded."""
    plan_lga(db_session, "Newcastle")
    result = deploy(db_session, "Newcastle")
    assert result["status"] == "refused"
    assert "clearance" in result["reason"]
    record = list_deployments(db_session)[0]
    assert record.spheres_deployed == 0
