"""API smoke tests: every router, auth on writes, and the mode gate."""

from tests.conftest import AUTH_HEADERS


def test_health_and_root(client):
    """Health and landing page answer; landing page states prototype status."""
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    root = client.get("/")
    assert root.status_code == 200
    assert "Prototype" in root.text
    docs = client.get("/docs")
    assert docs.status_code == 200


def test_sage_status_and_locks_order(client):
    """S.A.G.E. status lists the Four Locks in Doctrine §6 order."""
    response = client.get("/sage/status")
    assert response.status_code == 200
    body = response.json()
    assert body["locks_order"] == ["IAI", "INI", "IOI", "AIA"]
    assert body["full_name"] == "Sovereign Autonomous Governance Engine"


def test_writes_require_operator_token(client):
    """Write endpoints refuse without a valid operator token."""
    assert client.post("/sage/evaluate-pricing", json={
        "base_price": 200, "price": 250, "property_id": "p1",
    }).status_code == 401
    assert client.post("/sage/evaluate-pricing", json={
        "base_price": 200, "price": 250, "property_id": "p1",
    }, headers={"Authorization": "Bearer wrong"}).status_code == 401


def test_sage_evaluations_seal_decisions(client):
    """Pricing, booking and action evaluations seal decisions to the chain."""
    pricing = client.post("/sage/evaluate-pricing", json={
        "base_price": 200, "price": 250, "property_id": "p1",
    }, headers=AUTH_HEADERS)
    assert pricing.status_code == 200
    assert pricing.json()["decision"] == "PERMIT"
    assert pricing.json()["decision_record_id"] == 1

    booking = client.post("/sage/evaluate-booking", json={
        "property_id": "p1", "guests": 11, "capacity": 10,
    }, headers=AUTH_HEADERS)
    assert booking.status_code == 200
    assert booking.json()["decision"] == "DENY"

    backup = client.post("/sage/evaluate-action", json={
        "action": "database backup", "subsystem": "EPICOS",
    }, headers=AUTH_HEADERS)
    assert backup.json()["decision"] == "PERMIT"

    export = client.post("/sage/evaluate-action", json={
        "action": "data export", "subsystem": "EPICOS",
    }, headers=AUTH_HEADERS)
    assert export.json()["decision"] == "ESCALATE"
    assert export.json()["escalation_target"] == "Compliance Officer"

    decisions = client.get("/sage/decisions")
    assert decisions.json()["count"] == 4
    verify = client.get("/sage/decisions/verify")
    assert verify.json()["chain_valid"] is True


def test_epic_events_routing_and_allocation(client):
    """Event ingestion updates pressure; routing and allocation work."""
    unauthed = client.post("/epic/events", json={
        "node_id": "HUB-NCL", "event_type": "shock", "value": 0.8,
    })
    assert unauthed.status_code == 401

    event = client.post("/epic/events", json={
        "node_id": "HUB-NCL", "event_type": "shock", "value": 0.8,
    }, headers=AUTH_HEADERS)
    assert event.status_code == 200
    assert event.json()["pressure_after"] == 0.8

    unknown = client.post("/epic/events", json={
        "node_id": "NOPE", "event_type": "shock", "value": 0.8,
    }, headers=AUTH_HEADERS)
    assert unknown.status_code == 404

    pressure = client.get("/epic/pressure/HUB-NCL")
    assert pressure.json()["pressure"] == 0.8

    route = client.post("/epic/route", json={
        "from_node": "HUB-NCL", "to_node": "DEM-MUS-3",
    })
    assert route.status_code == 200
    assert route.json()["path"][0] == "HUB-NCL"
    assert route.json()["path"][-1] == "DEM-MUS-3"

    allocation = client.post("/epic/allocations", json={
        "from_node": "HUB-NCL", "to_node": "DEM-EME-1",
        "resource_type": "emergency_crew", "quantity": 10, "priority": 4,
    }, headers=AUTH_HEADERS)
    assert allocation.status_code == 200
    assert allocation.json()["sage_decision_id"] == "PERMIT"
    assert client.get("/epic/allocations").json()["count"] == 1


def test_flow_graph_endpoints(client):
    """Graph summary, single node, 404, and reset."""
    graph = client.get("/flow/graph")
    assert graph.json()["nodes"] == 50
    node = client.get("/flow/nodes/HUB-NCL")
    assert node.json()["kind"] == "hub"
    assert client.get("/flow/nodes/NOPE").status_code == 404
    reset = client.post("/flow/reset", headers=AUTH_HEADERS)
    assert reset.json()["reset"] is True


def test_worldview_console_and_summary(client):
    """HTML console renders; JSON summary reports live counts."""
    console = client.get("/worldview")
    assert console.status_code == 200
    assert "WORLDVIEW" in console.text
    summary = client.get("/worldview/api/summary")
    assert summary.status_code == 200
    assert summary.json()["graph"]["nodes"] == 50
    assert summary.json()["counts"]["lgas_deployed"] == 0


def test_register_endpoints(client):
    """85 positions, single position, annexes, 404."""
    all_positions = client.get("/register")
    assert all_positions.json()["count"] == 85
    one = client.get("/register/23")
    assert one.json()["number"] == 23
    assert "10 hand units" in one.json()["notes"]
    annexes = client.get("/register/annexes")
    assert annexes.json()["count"] == 8
    assert client.get("/register/999").status_code == 404


def test_deployment_endpoints(client):
    """Scale model, planning, and the refusal to deploy."""
    scale = client.get("/deployment/scale")
    assert scale.json()["lgas"] == 538
    assert scale.json()["spheres"] == 538
    assert scale.json()["hand_units"] == 5380
    assert client.get("/deployment/scale?lga_count=568").status_code == 400

    planned = client.post("/deployment/lgas", json={"lga_name": "Newcastle"},
                          headers=AUTH_HEADERS)
    assert planned.status_code == 200
    assert planned.json()["status"] == "planned"
    assert planned.json()["spheres_deployed"] == 0

    deploy = client.post("/deployment/lgas/Newcastle/deploy", headers=AUTH_HEADERS)
    assert deploy.json()["status"] == "refused"
    assert client.get("/deployment/lgas").json()["count"] == 1


def test_epicos_mode_gate(client):
    """Production is refused without clearance; clearance opens the gate."""
    modes = client.get("/epicos/modes")
    assert modes.json()["default"] == "Simulation"

    refused = client.post("/epicos/mode", json={"mode": "Production"},
                          headers=AUTH_HEADERS)
    assert refused.status_code == 403

    simulation = client.post("/epicos/mode", json={"mode": "Simulation"},
                             headers=AUTH_HEADERS)
    assert simulation.status_code == 200
    assert simulation.json()["mode"] == "Simulation"

    bogus = client.post("/epicos/mode-with-clearance", json={
        "mode": "Controlled-Live", "clearance_decision_id": 9999,
    }, headers=AUTH_HEADERS)
    assert bogus.status_code == 403

    # Seal a PERMIT decision, then use it as clearance.
    pricing = client.post("/sage/evaluate-pricing", json={
        "base_price": 200, "price": 250, "property_id": "p1",
    }, headers=AUTH_HEADERS)
    clearance_id = pricing.json()["decision_record_id"]
    cleared = client.post("/epicos/mode-with-clearance", json={
        "mode": "Controlled-Live", "clearance_decision_id": clearance_id,
    }, headers=AUTH_HEADERS)
    assert cleared.status_code == 200
    assert cleared.json()["mode"] == "Controlled-Live"

    status = client.get("/epicos/status")
    assert status.json()["mode"] == "Controlled-Live"
    assert status.json()["chain_valid"] is True
    assert client.get("/epicos/audit/verify").json()["chain_valid"] is True


def test_bob_endpoints(client):
    """Stub reply, records, and the specified-only Will Protocol."""
    status = client.get("/bob/status")
    assert status.json()["status"] == "Prototype v0.2.0"
    assert len(client.get("/bob/modes").json()["modes"]) == 7

    reply = client.post("/bob/reply", json={"prompt": "hello", "mode": "Coach"},
                        headers=AUTH_HEADERS)
    assert reply.status_code == 200
    assert reply.json()["stub"] is True
    assert reply.json()["mode"] == "Coach"

    records = client.get("/bob/records")
    assert records.json()["count"] == 1

    will = client.get("/bob/will-protocol")
    assert will.json()["status"] == "specified-only"
    assert will.json()["executed"] is False


def test_age_endpoints(client):
    """Tenancy, rent change, and emergency accommodation governance."""
    assert client.get("/age/status").json()["full_name"] == (
        "Accommodation Governance Engine"
    )
    tenancy_ok = client.post("/age/evaluate-tenancy", json={
        "occupants": 3, "bedrooms": 2,
    }, headers=AUTH_HEADERS)
    assert tenancy_ok.json()["decision"] == "PERMIT"
    tenancy_over = client.post("/age/evaluate-tenancy", json={
        "occupants": 5, "bedrooms": 2,
    }, headers=AUTH_HEADERS)
    assert tenancy_over.json()["decision"] == "DENY"

    rent_ok = client.post("/age/evaluate-rent-change", json={
        "current_rent": 100, "proposed_rent": 105,
    }, headers=AUTH_HEADERS)
    assert rent_ok.json()["decision"] == "PERMIT"
    rent_high = client.post("/age/evaluate-rent-change", json={
        "current_rent": 100, "proposed_rent": 150,
    }, headers=AUTH_HEADERS)
    assert rent_high.json()["decision"] == "ESCALATE"

    # Emergency accommodation over capacity escalates — never denies.
    emergency = client.post("/age/evaluate-emergency-accommodation", json={
        "people": 12, "beds_available": 10,
    }, headers=AUTH_HEADERS)
    assert emergency.json()["decision"] == "ESCALATE"
