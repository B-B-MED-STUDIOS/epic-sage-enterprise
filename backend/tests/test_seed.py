"""Seed test: the bundled Hunter scenario loads against the real graph.

Guards the regression where the scenario referenced a node (DEM-NCL-5)
outside the 50-node graph's four demand nodes per hub.
"""

import json
from pathlib import Path

from app.services.deployment.model import seed_hunter
from app.services.epic.engine import EpicEngine


def test_hunter_scenario_loads(db_session):
    """The bundled scenario's nodes all exist; events + allocations load."""
    seed_hunter(db_session)
    scenario_path = (
        Path(__file__).resolve().parent.parent
        / "app"
        / "data"
        / "hunter_scenario.json"
    )
    scenario = json.loads(scenario_path.read_text())
    result = EpicEngine(db_session).load_scenario(scenario)
    assert result["events_ingested"] == 5
    assert result["allocations"] == 3
    engine = EpicEngine(db_session)
    assert len(engine.list_events()) == 5
    assert len(engine.list_allocations()) == 3
    # The surge raised pressure on the port hub.
    assert engine.get_pressure("HUB-NCL") > 0
