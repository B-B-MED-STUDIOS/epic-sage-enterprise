"""Shared exceptions for governed-action failures.

Safe refusal (No-Failure Rule, Doctrine §5): a refused action raises one of
these with a reason; routers translate them into explicit HTTP errors.
Nothing fails silently.
"""


class GovernanceError(Exception):
    """Base class for governed-action refusals."""


class UnknownSubsystemError(GovernanceError):
    """Subsystem is not in the registry — undeclared interface (IAI)."""


class UnknownNodeError(GovernanceError):
    """Flow-graph node id does not exist."""


class SageBlockedError(GovernanceError):
    """S.A.G.E. refused clearance for a governed action."""

    def __init__(self, reason: str, decision_id: str | None = None):
        super().__init__(reason)
        self.reason = reason
        self.decision_id = decision_id


class InsufficientCapacityError(GovernanceError):
    """Not enough capacity at the source node for the requested allocation."""

    def __init__(self, available: float, requested: float):
        super().__init__(
            f"Insufficient capacity ({available} < {requested})"
        )
        self.available = available
        self.requested = requested


class ChainCompromisedError(GovernanceError):
    """An audit chain failed verification — governed actions must refuse."""


class ProductionEscalationRefusedError(GovernanceError):
    """EPIC.OS may not enter Production without S.A.G.E. clearance."""
