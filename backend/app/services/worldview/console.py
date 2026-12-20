"""WORLDVIEW — operational console and summary view.

WORLDVIEW is a read view over the other services: it summarises events,
allocations, decisions, deployments and graph pressure, and renders the
HTML console (auto-refresh every 10 seconds). It holds no state of its
own and makes no decisions. All figures shown are from this deployment's
own database — nothing is invented, and the console is labelled as a
prototype demonstrator.
"""

from __future__ import annotations

from app.models.records import Allocation, AuditEntry, DecisionRecord, EpicEvent, LgaDeployment
from app.services.epicos.runtime import EpicosRuntime
from app.services.flow.graph import get_flow_graph


def build_summary(db, runtime: EpicosRuntime | None = None) -> dict:
    """Build the WORLDVIEW summary from live state."""
    graph = get_flow_graph()
    runtime = runtime or EpicosRuntime(db)
    return {
        "status": "Prototype demonstrator — simulation data only, nothing deployed.",
        "mode": runtime.mode,
        "counts": {
            "events": db.query(EpicEvent).count(),
            "allocations": db.query(Allocation).count(),
            "decisions": db.query(DecisionRecord).count(),
            "audit_entries": db.query(AuditEntry).count(),
            "lgas_planned": db.query(LgaDeployment).count(),
            "lgas_deployed": db.query(LgaDeployment)
            .filter(LgaDeployment.spheres_deployed > 0)
            .count(),
        },
        "graph": graph.summary(),
        "deployments": [
            {
                "lga": d.lga_name,
                "status": d.status,
                "spheres_planned": d.spheres_planned,
                "hand_units_planned": d.hand_units_planned,
                "spheres_deployed": d.spheres_deployed,
                "hand_units_deployed": d.hand_units_deployed,
            }
            for d in db.query(LgaDeployment).order_by(LgaDeployment.lga_name).all()
        ],
        "recent_events": [
            {
                "node_id": e.node_id,
                "event_type": e.event_type,
                "value": e.value,
                "pressure_after": e.pressure_after,
                "created_at": e.created_at.isoformat(),
            }
            for e in db.query(EpicEvent).order_by(EpicEvent.id.desc()).limit(10).all()
        ],
    }


def render_console(db) -> str:
    """Render the WORLDVIEW HTML console (auto-refresh 10s)."""
    summary = build_summary(db)
    counts = summary["counts"]
    rows = "".join(
        f"<tr><td>{d['lga']}</td><td>{d['status']}</td>"
        f"<td>{d['spheres_planned']} sphere + {d['hand_units_planned']} hand units planned</td>"
        f"<td>{d['spheres_deployed']} deployed</td></tr>"
        for d in summary["deployments"]
    )
    events = "".join(
        f"<tr><td>{e['node_id']}</td><td>{e['event_type']}</td><td>{e['value']}</td>"
        f"<td>{e['pressure_after']}</td></tr>"
        for e in summary["recent_events"]
    )
    top = "".join(
        f"<li>{n['id']}: {n['pressure']}</li>" for n in summary["graph"]["top_pressure"]
    ) or "<li>No pressure recorded yet.</li>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>WORLDVIEW — EPIC // S.A.G.E.</title>
<meta http-equiv="refresh" content="10">
<style>body{{font-family:system-ui,sans-serif;margin:2rem;color:#111}}
table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:.4rem .8rem;text-align:left}}
.notice{{background:#fff3cd;border:1px solid #e6c200;padding:.8rem;margin-bottom:1rem}}</style>
</head>
<body>
<h1>WORLDVIEW — EPIC // S.A.G.E. console</h1>
<p class="notice">Prototype demonstrator — simulation data only. Nothing here is
deployed, live, or certified. Mode: {summary["mode"]}.</p>
<h2>Counts</h2>
<p>Events: {counts["events"]} &middot; Allocations: {counts["allocations"]} &middot;
Decisions: {counts["decisions"]} &middot; Audit entries: {counts["audit_entries"]} &middot;
LGAs planned: {counts["lgas_planned"]} &middot; LGAs deployed: {counts["lgas_deployed"]}</p>
<h2>Flow graph</h2>
<p>{summary["graph"]["nodes"]} nodes, {summary["graph"]["edges"]} edges.
Top pressure:</p>
<ul>{top}</ul>
<h2>Deployments (Hunter, planned)</h2>
<table><tr><th>LGA</th><th>Status</th><th>Plan</th><th>Deployed</th></tr>{rows}</table>
<h2>Recent events</h2>
<table><tr><th>Node</th><th>Type</th><th>Value</th><th>Pressure after</th></tr>{events}</table>
<p><a href="/worldview/api/summary">JSON summary</a> &middot; <a href="/docs">API docs</a></p>
</body>
</html>"""
