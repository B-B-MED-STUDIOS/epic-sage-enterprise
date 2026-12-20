"""Seed the database: Hunter LGAs (planned, zero deployed) + the Hunter
Region Accommodation Surge scenario.

Usage:  python seed.py            (from backend/)
         python -m seed           (from backend/)

Idempotent for LGAs (plan_lga returns the existing record); scenario
events and allocations are appended on each run, so run once per fresh
database. The scenario is simulation data only — nothing is deployed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.core.database import SessionLocal, init_db
from app.services.deployment.model import seed_hunter
from app.services.epic.engine import EpicEngine


def main() -> None:
    init_db()
    db = SessionLocal()
    try:
        lgas = seed_hunter(db)
        scenario_path = Path(__file__).resolve().parent / "app" / "data" / "hunter_scenario.json"
        scenario = json.loads(scenario_path.read_text())
        result = EpicEngine(db).load_scenario(scenario)
        print(f"Seeded {len(lgas)} Hunter LGAs as planned (0 deployed).")
        print(f"Scenario '{scenario['scenario']}': {result['events_ingested']} events, "
              f"{result['allocations']} allocations.")
        print("Seed complete. Nothing is deployed; this is simulation data only.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
