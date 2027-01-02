"""How far a run is, for whoever follows it."""

from jupiter.framework.run.run import Run
from jupiter.framework.run.status import RunStatus
from jupiter.framework.value import CompositeValue, value


@value
class RunSummary(CompositeValue):
    """How far a run is, for whoever follows it. What only the agent needs is not in it."""

    status: RunStatus
    problem: str | None
    cost_usd: float
    cost_limit_usd: float

    @staticmethod
    def of(run: Run) -> "RunSummary":
        """How far a run is."""
        return RunSummary(
            status=run.status,
            problem=run.problem,
            cost_usd=run.cost_usd,
            cost_limit_usd=run.cost_limit_usd,
        )
