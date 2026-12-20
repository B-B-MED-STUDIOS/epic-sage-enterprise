"""Flow Graph API — the 50-node Hunter network graph."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import require_operator_token
from app.core.exceptions import UnknownNodeError
from app.services.flow.graph import get_flow_graph

router = APIRouter(prefix="/flow", tags=["Flow Graph"])


@router.get("/graph")
def graph_summary() -> dict:
    """Graph summary: node/edge counts and highest-pressure nodes."""
    return get_flow_graph().summary()


@router.get("/nodes/{node_id}")
def get_node(node_id: str) -> dict:
    """One node's record."""
    try:
        return get_flow_graph().get_node(node_id)
    except UnknownNodeError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/reset", dependencies=[Depends(require_operator_token)])
def reset_graph() -> dict:
    """Reset all node pressure to zero (fresh simulation)."""
    graph = get_flow_graph()
    graph.reset()
    return {"reset": True, "nodes": graph.summary()["nodes"]}
