"""EPIC — event fusion, predictive routing, allocation.

EPIC is advisory and presentational only (Doctrine §9): it fuses events,
predicts routes and proposes allocations, but it cannot enforce, approve
or grant access. Every allocation is governed by the Four Locks first; a
lock refusal blocks the allocation with SageBlockedError, and the
governing decision is sealed into the decision chain.

State is persisted: events and allocations live in the database, pressure
lives on the Flow graph.
"""

from __future__ import annotations

from datetime import datetime, timezone

from app.core.exceptions import SageBlockedError, UnknownNodeError
from app.models.records import Allocation, EpicEvent
from app.services.flow.graph import FlowGraph, get_flow_graph
from app.services.governance.locks import LockCheck, enforce_locks
from app.services.governance.sage import DecisionType, SAGERulesEngine


class EpicEngine:
    """EPIC service: event fusion + routing + governed allocation."""

    def __init__(self, db, graph: FlowGraph | None = None) -> None:
        self.db = db
        self.graph = graph or get_flow_graph()
        self.sage = SAGERulesEngine()

    # -- Event fusion ---------------------------------------------------------

    def ingest_event(
        self, node_id: str, event_type: str, value: float, source: str = "system"
    ) -> EpicEvent:
        """Ingest one event: update node pressure, persist the event."""
        if node_id not in self.graph.nodes:
            raise UnknownNodeError(f"Unknown node: {node_id}")
        pressure_after = self.graph.apply_event(node_id, value)
        event = EpicEvent(
            created_at=datetime.now(timezone.utc),
            node_id=node_id,
            event_type=event_type,
            value=value,
            source=source,
            pressure_after=pressure_after,
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def get_pressure(self, node_id: str) -> float:
        """Current pressure on a node (0.0 - 1.0)."""
        return self.graph.get_pressure(node_id)

    def list_events(self, limit: int = 100) -> list[EpicEvent]:
        """Most recent events, newest first."""
        return (
            self.db.query(EpicEvent)
            .order_by(EpicEvent.id.desc())
            .limit(limit)
            .all()
        )

    # -- Predictive routing ----------------------------------------------------

    def predict_route(self, from_node: str, to_node: str) -> dict:
        """Shortest path between two nodes on the Flow graph."""
        path = self.graph.shortest_path(from_node, to_node)
        return {
            "from": from_node,
            "to": to_node,
            "path": path,
            "hops": len(path) - 1,
            "total_pressure": round(sum(self.graph.get_pressure(n) for n in path), 4),
        }

    # -- Allocation ------------------------------------------------------------

    def allocate(
        self,
        from_node: str,
        to_node: str,
        resource_type: str,
        quantity: float,
        priority: int = 1,
    ) -> Allocation:
        """Allocate resources between two nodes, governed by the Four Locks.

        A lock refusal blocks the allocation. A permitted allocation is
        sealed as a S.A.G.E. Determination in the decision chain.
        """
        if from_node not in self.graph.nodes:
            raise UnknownNodeError(f"Unknown node: {from_node}")
        if to_node not in self.graph.nodes:
            raise UnknownNodeError(f"Unknown node: {to_node}")
        allowed, deciding_lock, outcomes = enforce_locks(
            LockCheck(
                action=f"allocate {resource_type} from {from_node} to {to_node}",
                subsystem="EPIC",
            )
        )
        if not allowed:
            refusing = next(o for o in outcomes if o.lock == deciding_lock)
            raise SageBlockedError(
                f"Allocation denied by lock {deciding_lock}: {refusing.reason}"
            )
        allocation = Allocation(
            created_at=datetime.now(timezone.utc),
            from_node=from_node,
            to_node=to_node,
            resource_type=resource_type,
            quantity=quantity,
            priority=priority,
            sage_decision_id="PERMIT",
        )
        self.db.add(allocation)
        self.db.commit()
        self.db.refresh(allocation)
        # Seal the governing PERMIT explicitly: the locks passed, so the
        # allocation is permitted under the Four Locks.
        from app.services.governance.sage import Decision, SageDecision

        self.sage.seal(
            self.db,
            SageDecision(
                decision=Decision.PERMIT,
                decision_type=DecisionType.DETERMINATION,
                jurisdiction=self.sage.jurisdiction,
                subsystem="EPIC",
                action=f"allocate {resource_type} from {from_node} to {to_node}",
                outcome="Permitted",
                reason="Four Locks passed; allocation recorded.",
                metadata={"allocation_id": allocation.id, "quantity": quantity},
            ),
        )
        return allocation

    def list_allocations(self, limit: int = 100) -> list[Allocation]:
        """Most recent allocations, newest first."""
        return (
            self.db.query(Allocation)
            .order_by(Allocation.id.desc())
            .limit(limit)
            .all()
        )

    # -- Scenario --------------------------------------------------------------

    def load_scenario(self, scenario: dict) -> dict:
        """Load a scenario dict (events + allocations) into the engine."""
        ingested = 0
        for event in scenario.get("events", []):
            self.ingest_event(
                event["node_id"],
                event["event_type"],
                float(event["value"]),
                event.get("source", "scenario"),
            )
            ingested += 1
        allocated = 0
        for item in scenario.get("allocations", []):
            self.allocate(
                item["from_node"],
                item["to_node"],
                item["resource_type"],
                float(item["quantity"]),
                int(item.get("priority", 1)),
            )
            allocated += 1
        return {"events_ingested": ingested, "allocations": allocated}
