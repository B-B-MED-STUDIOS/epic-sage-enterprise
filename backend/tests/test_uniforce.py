"""UNI-FORCE tests: catalogue, signal evaluation, incidents, posture, locks, auth."""

from app.services.governance.sage import Decision
from app.services.uniforce.checklist import TOTAL_WEIGHT, score_checklist
from app.services.uniforce.engine import UniForceEngine, risk_level_for_score
from app.services.uniforce.threats import FIRST_THREAT_ID, list_threats
from tests.conftest import AUTH_HEADERS

# Four phishing indicators: 9 + 9 + 10 + 8 = 36 of 47 total weight -> 77, critical.
HIGH_RISK_INDICATORS = [
    "ph-urgent-payment",
    "ph-domain-mismatch",
    "ph-bank-details-change",
    "ph-fake-login-link",
]


def test_status_endpoint(client):
    """Status names the service, counts the threats, and states the proposal."""
    response = client.get("/uniforce/status")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "UNI-FORCE"
    assert data["full_name"] == (
        "UNI-FORCE — Affordable Cyber Defence for Small Business and Councils"
    )
    assert data["status"] == "Prototype"
    assert data["certification"] == "None"
    assert data["threats"] == len(list_threats())
    assert "no pilot" in data["note"]
    assert "PROPOSED" in data["note"]
    assert "Matt decides" in data["note"]


def test_threats_list(client):
    """Catalogue lists every threat in summary form."""
    response = client.get("/uniforce/threats")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == len(list_threats())
    assert data["count"] >= 6
    ids = {t["id"] for t in data["threats"]}
    assert FIRST_THREAT_ID in ids
    for threat in data["threats"]:
        assert threat["name"] and threat["category"] and threat["severity"]
        assert threat["summary"] and threat["targets"] and threat["warning_signs"]
        assert "how_it_works" not in threat  # summary form only


def test_threat_detail_and_404(client):
    """Full threat detail, exactly one proposed first threat, 404 unknown."""
    response = client.get(f"/uniforce/threats/{FIRST_THREAT_ID}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == FIRST_THREAT_ID
    assert data["first_threat_proposed"] is True
    assert data["how_it_works"]
    assert data["indicators"]
    assert data["playbook"]["title"]
    assert data["playbook"]["steps"]

    proposed = [
        t for t in list_threats() if t.first_threat_proposed
    ]
    assert len(proposed) == 1
    assert proposed[0].id == FIRST_THREAT_ID

    other = client.get("/uniforce/threats/ransomware")
    assert other.status_code == 200
    assert other.json()["first_threat_proposed"] is False

    assert client.get("/uniforce/threats/no-such-threat").status_code == 404


def test_risk_levels():
    """Low < 25, medium < 50, high < 75, critical >= 75."""
    assert risk_level_for_score(0) == "low"
    assert risk_level_for_score(24) == "low"
    assert risk_level_for_score(25) == "medium"
    assert risk_level_for_score(49) == "medium"
    assert risk_level_for_score(50) == "high"
    assert risk_level_for_score(74) == "high"
    assert risk_level_for_score(75) == "critical"
    assert risk_level_for_score(100) == "critical"


def test_evaluate_signal_high_risk(client):
    """Matched high-risk phishing signal: score 77, critical, governed, sealed."""
    response = client.post(
        "/uniforce/evaluate-signal",
        json={
            "signal_type": "suspicious email",
            "description": "Supplier sent an urgent invoice with new bank details",
            "indicators": HIGH_RISK_INDICATORS,
            "site": "Pilot site",
        },
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["threat_id"] == "phishing-bec"
    assert data["threat_name"] == "Phishing / business email compromise"
    assert data["risk_score"] == 77
    assert data["risk_level"] == "critical"
    assert "Phishing" in data["explanation"]
    assert data["recommended_actions"]
    # Playbook steps are unknown actions to the Policy Gate, so they escalate.
    assert data["decision"] == "ESCALATE"
    assert data["deciding_lock"] is None
    assert isinstance(data["decision_record_id"], int)
    assert data["decision_record_id"] > 0


def test_evaluate_signal_no_match(client):
    """No indicator matches: null threat, score 0, low, plain explanation."""
    response = client.post(
        "/uniforce/evaluate-signal",
        json={
            "signal_type": "odd noise",
            "description": "The printer is making a strange sound",
            "indicators": [],
        },
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["threat_id"] is None
    assert data["threat_name"] is None
    assert data["risk_score"] == 0
    assert data["risk_level"] == "low"
    assert "No known threat matched" in data["explanation"]
    assert data["recommended_actions"] == []
    assert data["decision"] == "PERMIT"
    assert isinstance(data["decision_record_id"], int)


def test_evaluate_signal_unknown_indicators_ignored(client):
    """Unknown indicator ids are ignored, not an error."""
    response = client.post(
        "/uniforce/evaluate-signal",
        json={
            "signal_type": "suspicious email",
            "description": "Urgent payment request",
            "indicators": ["not-a-real-indicator", "ph-urgent-payment"],
        },
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["threat_id"] == "phishing-bec"
    # 9 of 47 -> 19, low.
    assert data["risk_score"] == 19
    assert data["risk_level"] == "low"


def test_evaluate_signal_lock_refusal(client):
    """A signal describing data going offshore is DENIED by IAI and sealed."""
    response = client.post(
        "/uniforce/evaluate-signal",
        json={
            "signal_type": "data movement",
            "description": "Customer records are being uploaded to an offshore file-sharing service",
            "indicators": ["ph-domain-mismatch", "ph-bank-details-change"],
        },
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["threat_id"] == "phishing-bec"
    assert data["decision"] == "DENY"
    assert data["deciding_lock"] == "IAI"
    assert isinstance(data["decision_record_id"], int)


def test_engine_lock_refusal_direct(db_session):
    """Engine-level: a defence action that moves data offshore is DENIED by IAI."""
    engine = UniForceEngine()
    decision, record = engine.evaluate_defence_action(
        "share customer data externally with an offshore vendor", db_session
    )
    assert decision.decision == Decision.DENY
    assert decision.deciding_lock == "IAI"
    assert record is not None
    assert record.decision == "DENY"
    assert record.deciding_lock == "IAI"


def test_incident_lifecycle(client):
    """Create, list, advance open -> contained -> resolved; 400 then, 404 unknown."""
    create = client.post(
        "/uniforce/incidents",
        json={
            "threat_id": "phishing-bec",
            "site": "Pilot site",
            "description": "Staff member clicked a fake invoice link",
        },
        headers=AUTH_HEADERS,
    )
    assert create.status_code == 200
    incident = create.json()
    assert incident["status"] == "open"
    assert incident["threat_id"] == "phishing-bec"
    assert incident["created_at"]
    incident_id = incident["id"]

    listing = client.get("/uniforce/incidents")
    assert listing.status_code == 200
    assert listing.json()["count"] == 1
    assert listing.json()["incidents"][0]["id"] == incident_id

    first = client.post(
        f"/uniforce/incidents/{incident_id}/advance", headers=AUTH_HEADERS
    )
    assert first.status_code == 200
    assert first.json()["status"] == "contained"
    assert isinstance(first.json()["decision_record_id"], int)

    second = client.post(
        f"/uniforce/incidents/{incident_id}/advance", headers=AUTH_HEADERS
    )
    assert second.status_code == 200
    assert second.json()["status"] == "resolved"

    third = client.post(
        f"/uniforce/incidents/{incident_id}/advance", headers=AUTH_HEADERS
    )
    assert third.status_code == 400

    assert (
        client.post("/uniforce/incidents/99999/advance", headers=AUTH_HEADERS).status_code
        == 404
    )


def test_incident_unknown_threat_400(client):
    """Creating an incident for an unknown threat is a 400."""
    response = client.post(
        "/uniforce/incidents",
        json={"threat_id": "no-such-threat", "site": "Pilot site", "description": "x"},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 400


def test_posture_scoring_math(client):
    """Posture starts at 0; completing known items gives the weighted score.

    mfa-email (10) + backups-offline (10) + auto-updates (9) = 29 of
    TOTAL_WEIGHT, so score is round(100 * 29 / TOTAL_WEIGHT).
    """
    fresh = client.get("/uniforce/posture/Pilot site")
    assert fresh.status_code == 200
    data = fresh.json()
    assert data["score"] == 0
    assert data["completed"] == 0
    assert data["total"] == 14
    assert all(item["done"] is False for item in data["checklist"])

    for item_id in ("mfa-email", "backups-offline", "auto-updates"):
        update = client.post(
            "/uniforce/posture/Pilot site/checklist",
            json={"item_id": item_id, "done": True},
            headers=AUTH_HEADERS,
        )
        assert update.status_code == 200

    scored = client.get("/uniforce/posture/Pilot site").json()
    assert scored["completed"] == 3
    assert scored["total"] == 14
    assert scored["score"] == round(100 * 29 / TOTAL_WEIGHT)
    assert scored["score"] == 27

    # Pure function agrees with the endpoint.
    assert score_checklist({"mfa-email", "backups-offline", "auto-updates"}) == (
        27,
        3,
        14,
    )

    # Unchecking one item drops the score.
    client.post(
        "/uniforce/posture/Pilot site/checklist",
        json={"item_id": "auto-updates", "done": False},
        headers=AUTH_HEADERS,
    )
    rescored = client.get("/uniforce/posture/Pilot site").json()
    assert rescored["completed"] == 2
    assert rescored["score"] == round(100 * 20 / TOTAL_WEIGHT)


def test_checklist_unknown_item_400(client):
    """Updating an unknown checklist item is a 400."""
    response = client.post(
        "/uniforce/posture/Pilot site/checklist",
        json={"item_id": "not-a-real-item", "done": True},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 400


def test_playbooks_list(client):
    """One playbook per threat, with steps."""
    response = client.get("/uniforce/playbooks")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == len(list_threats())
    assert len(data["playbooks"]) == data["count"]
    for playbook in data["playbooks"]:
        assert playbook["threat_id"] and playbook["title"]
        assert playbook["steps"]
        for step in playbook["steps"]:
            assert step["step"] and step["detail"]


def test_writes_require_token(client):
    """Writes without the operator token are 401; reads stay open."""
    assert client.get("/uniforce/status").status_code == 200
    assert client.get("/uniforce/threats").status_code == 200
    assert client.get("/uniforce/incidents").status_code == 200
    assert client.get("/uniforce/posture/Pilot site").status_code == 200
    assert client.get("/uniforce/playbooks").status_code == 200

    assert (
        client.post(
            "/uniforce/evaluate-signal",
            json={"signal_type": "x", "description": "x", "indicators": []},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/uniforce/incidents",
            json={"threat_id": "phishing-bec", "site": "s", "description": "d"},
        ).status_code
        == 401
    )
    assert (
        client.post("/uniforce/incidents/1/advance").status_code == 401
    )
    assert (
        client.post(
            "/uniforce/posture/Pilot site/checklist",
            json={"item_id": "mfa-email", "done": True},
        ).status_code
        == 401
    )
