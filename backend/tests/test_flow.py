"""Flow graph tests: structure, routing, pressure, reset."""

import pytest

from app.core.exceptions import UnknownNodeError
from app.services.flow.graph import FlowGraph, get_flow_graph


def test_graph_structure():
    """50 nodes: 10 hubs + 40 demand nodes; 106 directed edges."""
    graph = get_flow_graph()
    summary = graph.summary()
    assert summary["nodes"] == 50
    assert summary["hubs"] == 10
    assert summary["demand_nodes"] == 40
    assert summary["edges"] == 106


def test_fresh_graph_is_independent():
    """A new FlowGraph instance starts with zero pressure everywhere."""
    graph = FlowGraph()
    assert graph.get_pressure("HUB-NCL") == 0.0
    assert graph.get_node("HUB-NCL")["kind"] == "hub"
    assert graph.get_node("DEM-NCL-1")["kind"] == "demand"


def test_shortest_path():
    """Every hub reaches every other hub; demand nodes hang off their hub."""
    graph = get_flow_graph()
    path = graph.shortest_path("HUB-NCL", "DEM-MUS-3")
    assert path[0] == "HUB-NCL"
    assert path[-1] == "DEM-MUS-3"
    assert len(path) >= 2
    assert graph.shortest_path("HUB-NCL", "HUB-NCL") == ["HUB-NCL"]


def test_unknown_node_raises():
    """Unknown nodes raise UnknownNodeError everywhere."""
    graph = get_flow_graph()
    with pytest.raises(UnknownNodeError):
        graph.get_node("NOPE")
    with pytest.raises(UnknownNodeError):
        graph.get_pressure("NOPE")
    with pytest.raises(UnknownNodeError):
        graph.shortest_path("HUB-NCL", "NOPE")


def test_pressure_clamps_and_resets():
    """Pressure accumulates, clamps at 1.0, and reset() zeroes it."""
    graph = get_flow_graph()
    assert graph.apply_event("HUB-NCL", 0.8) == pytest.approx(0.8)
    assert graph.apply_event("HUB-NCL", 0.5) == pytest.approx(1.0)  # clamped
    assert graph.get_pressure("HUB-NCL") == pytest.approx(1.0)
    graph.reset()
    assert graph.get_pressure("HUB-NCL") == 0.0
