"""How an agent is set up."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AgentOptions:
    """How a use case has its agent set up."""

    # How to go about the work, whatever it is told.
    instructions: str
