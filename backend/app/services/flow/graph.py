"""Flow Graph — the Hunter-region network graph (National Flow Graph).

50 nodes, built deterministically from a fixed definition — no randomness,
no external data:
- 10 hubs: the Hunter LGAs plus port, airport, hospital and emergency hubs.
- 40 demand nodes: four per hub (DEM-<hub>-1..4), each connected to its hub.

Hubs are connected in a ring plus a Newcastle-centred star, so every hub
is reachable from every other hub. Pressure is a 0.0-1.0 value per node:
events raise it, and it decays only when reset() is called (the graph is
resettable — a fresh simulation starts from zero pressure).
"""

from __future__ import annotations

import networkx as nx

from app.core.exceptions import UnknownNodeError

HUBS: list[str] = [
    "HUB-NCL",  # Newcastle
    "HUB-LKM",  # Lake Macquarie
    "HUB-MAI",  # Maitland
    "HUB-CES",  # Cessnock
    "HUB-SIN",  # Singleton
    "HUB-MUS",  # Muswellbrook
    "HUB-POR",  # Port of Newcastle
    "HUB-AIR",  # Newcastle Airport
    "HUB-HOS",  # Hospital network
    "HUB-EME",  # Emergency services
]

# Hub -> demand nodes (4 each, 40 total).
DEMAND_NODES: dict[str, list[str]] = {
    hub: [f"DEM-{hub[4:]}-{i}" for i in range(1, 5)] for hub in HUBS
}

# Hub-to-hub edges: a ring plus a Newcastle-centred star. Note the ring
# already contains EME-NCL, so the star's NCL-EME entry adds no new edges:
# 13 unique hub pairs = 26 directed edges; + 80 hub-demand = 106 total.
HUB_EDGES: list[tuple[str, str]] = [
    ("HUB-NCL", "HUB-LKM"),
    ("HUB-LKM", "HUB-MAI"),
    ("HUB-MAI", "HUB-CES"),
    ("HUB-CES", "HUB-SIN"),
    ("HUB-SIN", "HUB-MUS"),
    ("HUB-MUS", "HUB-POR"),
    ("HUB-POR", "HUB-AIR"),
    ("HUB-AIR", "HUB-HOS"),
    ("HUB-HOS", "HUB-EME"),
    ("HUB-EME", "HUB-NCL"),
    ("HUB-NCL", "HUB-MAI"),
    ("HUB-NCL", "HUB-POR"),
    ("HUB-NCL", "HUB-HOS"),
    ("HUB-NCL", "HUB-EME"),
]


class FlowGraph:
    """The 50-node Hunter flow graph with per-node pressure."""

    def __init__(self) -> None:
        self.graph = nx.DiGraph()
        self.pressure: dict[str, float] = {}
        self._build()

    def _build(self) -> None:
        for hub in HUBS:
            self.graph.add_node(hub, kind="hub")
            self.pressure[hub] = 0.0
            for demand in DEMAND_NODES[hub]:
                self.graph.add_node(demand, kind="demand")
                self.pressure[demand] = 0.0
                self.graph.add_edge(hub, demand)
                self.graph.add_edge(demand, hub)
        for source, target in HUB_EDGES:
            self.graph.add_edge(source, target)
            self.graph.add_edge(target, source)

    @property
    def nodes(self) -> set[str]:
        """All node ids."""
        return set(self.graph.nodes)

    def get_node(self, node_id: str) -> dict:
        """Return a node's record, or raise UnknownNodeError."""
        if node_id not in self.graph.nodes:
            raise UnknownNodeError(f"Unknown node: {node_id}")
        return {
            "id": node_id,
            "kind": self.graph.nodes[node_id]["kind"],
            "pressure": self.pressure[node_id],
            "neighbours": sorted(self.graph.successors(node_id)),
        }

    def get_pressure(self, node_id: str) -> float:
        """Current pressure on a node (0.0 - 1.0)."""
        if node_id not in self.pressure:
            raise UnknownNodeError(f"Unknown node: {node_id}")
        return self.pressure[node_id]

    def apply_event(self, node_id: str, value: float) -> float:
        """Apply an event's value to a node's pressure (clamped 0.0 - 1.0)
        and return the new pressure."""
        if node_id not in self.pressure:
            raise UnknownNodeError(f"Unknown node: {node_id}")
        self.pressure[node_id] = max(0.0, min(1.0, self.pressure[node_id] + value))
        return self.pressure[node_id]

    def shortest_path(self, from_node: str, to_node: str) -> list[str]:
        """Shortest path between two nodes, or raise UnknownNodeError."""
        if from_node not in self.graph.nodes:
            raise UnknownNodeError(f"Unknown node: {from_node}")
        if to_node not in self.graph.nodes:
            raise UnknownNodeError(f"Unknown node: {to_node}")
        try:
            return list(nx.shortest_path(self.graph, from_node, to_node))
        except nx.NetworkXNoPath:
            raise UnknownNodeError(f"No path from {from_node} to {to_node}")

    def top_pressure(self, limit: int = 5) -> list[dict]:
        """Nodes with the highest pressure, highest first."""
        ranked = sorted(self.pressure.items(), key=lambda item: item[1], reverse=True)
        return [
            {"id": node_id, "pressure": pressure}
            for node_id, pressure in ranked[:limit]
            if pressure > 0
        ]

    def summary(self) -> dict:
        """Graph summary."""
        return {
            "nodes": self.graph.number_of_nodes(),
            "edges": self.graph.number_of_edges(),
            "hubs": len(HUBS),
            "demand_nodes": sum(len(v) for v in DEMAND_NODES.values()),
            "top_pressure": self.top_pressure(),
        }

    def reset(self) -> None:
        """Reset all pressure to zero (fresh simulation)."""
        for node_id in self.pressure:
            self.pressure[node_id] = 0.0


# Module-level singleton: one graph per process, resettable.
_GRAPH = FlowGraph()


def get_flow_graph() -> FlowGraph:
    """Return the process-wide Flow graph."""
    return _GRAPH
